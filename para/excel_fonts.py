"""Preserve Excel's native rich-text runs when migrating mixed legacy cells."""
from copy import copy
from para.fonts import is_legacy_font, font_segments

def inline_font(font,name=None):
    from openpyxl.cell.text import InlineFont
    attrs=("charset","family","b","i","strike","outline","shadow","condense",
           "extend","color","sz","u","vertAlign","scheme")
    options={key:copy(getattr(font,key,None)) for key in attrs}
    original=getattr(font,"rFont",None) or getattr(font,"name",None)
    if name and name!=original:
        # Major/minor theme fonts can override the explicit replacement.
        options["scheme"]=None
    return InlineFont(rFont=name or original,**options)

def _plan(value,converter,legacy_converter,font,plan):
    hint=is_legacy_font(getattr(font,"rFont",None) or getattr(font,"name",None))
    result=(legacy_converter if hint and legacy_converter else converter)(value)
    segments=font_segments(value,result) if hint else None
    if not segments or not any(kind=="myanmar" for kind,_ in segments):
        return result,None
    return result,segments

def _blocks(segments,font,plan):
    from openpyxl.cell.rich_text import TextBlock
    return [TextBlock(inline_font(font,plan.for_script(kind)),value)
            for kind,value in segments if value]

def convert_cell(cell,converter,legacy_converter,plan):
    from openpyxl.cell.rich_text import CellRichText,TextBlock
    value=cell.value
    if isinstance(value,str):
        result,segments=_plan(value,converter,legacy_converter,cell.font,plan)
        if segments:
            if all(kind=="myanmar" for kind,_ in segments):
                new=copy(cell.font);new.name=plan.myanmar;new.scheme=None
                cell.font=new
                if result!=value:cell.value=result
            else:
                cell.value=CellRichText(_blocks(segments,cell.font,plan))
            return True
        elif result!=value:
            cell.value=result;return True
    elif isinstance(value,CellRichText):
        new=[];changed=False
        for block in value:
            explicit=isinstance(block,TextBlock)
            text=block.text if explicit else str(block)
            font=block.font if explicit else cell.font
            # Empty/missing inline font inherits the cell style.
            effective=font if (getattr(font,"rFont",None) or getattr(font,"name",None)) else cell.font
            result,segments=_plan(text,converter,legacy_converter,effective,plan)
            if segments:
                new.extend(_blocks(segments,font if explicit else cell.font,plan))
                changed=True
            elif explicit:
                new.append(TextBlock(copy(font),result))
                changed |= (result!=text)
            else:
                new.append(result);changed |= (result!=text)
        if changed:
            cell.value=CellRichText(new);return True
    return False
