import xml.etree.ElementTree as ET 
import os
import csv


def parse_xml(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()
    return root

def print_xml_structure(element, level=0):
    print("  " * level + f"- {element.tag}")
    for child in element:
        print_xml_structure(child, level + 1)

def print_xml_contents(element, level=0):
    print("  " * level + f"{element.tag}:")
    if element.text and element.text.strip():
        print("  " * (level + 1) + f"Texto: {element.text.strip()}")
    for key, value in element.attrib.items():
        print("  " * (level + 1) + f"Atributo {key}: {value}")
    for child in element:
        print_xml_contents(child, level + 1)

def main():
    directory = r'H:\Documentos\Facturas\2024\Febrero\Gastos\XML'
    sumaSubtotal = 0
    sumaTotal = 0
    totalIva = 0
    concentrado = []
    for filename in os.listdir(directory):
        if filename.endswith('.xml'):
            file_path = os.path.join(directory, filename)
            comprobanteT = {}
            iva = 0
            try:
                root = parse_xml(file_path)
                comprobante = root.attrib.items()
                impuestos = root.find('./{http://www.sat.gob.mx/cfd/4}Impuestos')
                emisor = root.find('./{http://www.sat.gob.mx/cfd/4}Emisor')
                receptor = root.find('./{http://www.sat.gob.mx/cfd/4}Receptor')
                complemento = root.find('./{http://www.sat.gob.mx/cfd/4}Complemento')
                timbreFiscal = complemento.find('./{http://www.sat.gob.mx/TimbreFiscalDigital}TimbreFiscalDigital')
                iva_raw= impuestos.attrib['TotalImpuestosTrasladados']
                if iva_raw is not None:
                    iva = float(iva_raw)
                    totalIva += iva
                for key, value in comprobante:
                    comprobanteT[key] = value
                sumaSubtotal += float(comprobanteT['SubTotal'])
                sumaTotal += float(comprobanteT['Total'])
                print(f"Archivo: {filename}, FolioFiscal: {timbreFiscal.attrib['UUID']}, Emisor: {emisor.attrib['Nombre']}, Receptor: {receptor.attrib['Nombre']}, Subtotal:  {comprobanteT['SubTotal']}, IVA: {iva}, Total: {comprobanteT['Total']}, TotalCalculado: {iva + float(comprobanteT['SubTotal'])}")
                concentrado.append({'Archivo': filename, 'FolioFiscal': timbreFiscal.attrib['UUID'], 'Emisor': emisor.attrib['Nombre'], 'Receptor': receptor.attrib['Nombre'], 'Subtotal': comprobanteT['SubTotal'], 'IVA': iva, 'Total': comprobanteT['Total'], 'TotalCalculado': iva + float(comprobanteT['SubTotal'])})
            except ET.ParseError as e:
                print(f"Error al analizar {filename}: {e}")
    print(f"Suma de Subtotales: {sumaSubtotal}, Total IVA: {totalIva}, Suma Total: {sumaTotal}, TotalCalculado: {sumaSubtotal + totalIva}")
    keys = concentrado[0].keys()
    with open('concentrado.csv', 'w', newline='') as output_file:
        dict_writer = csv.DictWriter(output_file, keys)
        dict_writer.writeheader()
        dict_writer.writerows(concentrado)
if __name__ == "__main__":
    main()


