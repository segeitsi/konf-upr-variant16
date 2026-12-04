from xml.etree import ElementTree

from .parser import Number


def add_value(parent, value):
    if isinstance(value, tuple):
        array = ElementTree.SubElement(parent, 'array')
        for child in value:
            add_value(array, child)
    elif isinstance(value, Number):
        ElementTree.SubElement(parent, 'number').text = value.text
    else:
        ElementTree.SubElement(parent, 'string').text = value


def to_xml(values):
    root = ElementTree.Element('config')
    for value in values:
        add_value(root, value)
    ElementTree.indent(root, space='  ')
    xml = ElementTree.tostring(root, encoding='utf-8', xml_declaration=True)
    return xml + b'\n'
