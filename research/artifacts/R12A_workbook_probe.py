"""R12A: synthetic, no real student data. Requires artifact_tool."""
from artifact_tool import Workbook, SpreadsheetFile
from pathlib import Path
import json, zipfile, re, xml.etree.ElementTree as ET

OUT=Path(__file__).resolve().parent
wb=Workbook.create()
s=wb.worksheets.add('Evidence')
s.get_range('A1:D1').values=[['Scenario','Marks','Weight','Weighted']]
s.get_range('A2:C4').values=[['Quiz',12,0.2],['Lab',18,0.3],['Absent',0,0.5]]
s.get_range('D2').formulas=[['=B2*C2']]
s.get_range('D2:D4').fill_down()
s.get_range('A6:A11').values=[['Correct weighted total'],['Misleading unweighted average'],['Input count incl zero'],['Sum of weights'],['Division-by-zero diagnostic'],['Missing-data diagnostic']]
s.get_range('B6').formulas=[['=SUM(D2:D4)']]
s.get_range('B7').formulas=[['=AVERAGE(B2:B4)']]
s.get_range('B8').formulas=[['=COUNT(B2:B4)']]
s.get_range('B9').formulas=[['=SUM(C2:C4)']]
s.get_range('B10').formulas=[['=1/0']]
s.get_range('B11').formulas=[['=IFERROR(B10,"error suppressed")']]
s.get_range('A1:D1').format = {'fill':'#164E63','font':{'bold':True,'color':'#FFFFFF'},'row_height':28}
s.get_range('A1:A11').format.column_width=31
s.get_range('B1:D11').format.column_width=18
s.get_range('C2:C4').set_number_format('0%')
s.get_range('D2:D4').set_number_format('0.00')
s.freeze_panes.freeze_rows(1)
result={}
for cell in ['D2','D3','D4','B6','B7','B8','B9','B10','B11']:
 try:
  result[cell]=s.get_range(cell).values
 except Exception as e:
  result[cell]={'error':repr(e)}
try:
 result['inspection']=wb.inspect({'kind':'table','range':'Evidence!A1:D11','include':'values,formulas','table_max_rows':12,'table_max_cols':4}).ndjson[:6500]
except Exception as e:result['inspection_error']=repr(e)
# Explicit oracle + two perturbation checks; never equate no formula errors with correctness.
assert abs(result['B6'][0][0] - (12*0.2+18*0.3+0*0.5)) < 1e-9
assert abs(result['B9'][0][0] - 1.0) < 1e-9
assert abs(result['B7'][0][0] - result['B6'][0][0]) > 1.0  # plausible but wrong alternative
assert result['B10'][0][0] == '#DIV/0!'
assert result['B11'][0][0] == 'error suppressed'
s.get_range('C3').values = [[0.4]]
perturbed = s.get_range('B6').values[0][0]
assert abs(perturbed - 9.6) < 1e-9
assert abs(s.get_range('B9').values[0][0] - 1.1) < 1e-9
s.get_range('C3').values = [[0.3]]
restored = s.get_range('B6').values[0][0]
assert abs(restored - 7.8) < 1e-9
result['test_summary'] = {
 'checks_passed': 8,
 'oracle_total': 7.8,
 'wrong_but_error_free_average': result['B7'][0][0],
 'perturbed_total': perturbed,
 'perturbed_weight_sum': 1.1,
 'restored_total': restored,
 'division_error': result['B10'][0][0],
 'masked_error': result['B11'][0][0],
 'experiment_scope': 'artifact_tool engine and OOXML export, single synthetic workbook; no Excel/Sheets/LO runtime test'
}
fn=OUT/'R12A_synthetic.xlsx'; SpreadsheetFile.export_xlsx(wb).save(str(fn))
result['xlsx_bytes']=fn.stat().st_size
with zipfile.ZipFile(fn) as z:
 xml=z.read('xl/worksheets/sheet1.xml')
 root=ET.fromstring(xml)
 ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 result['xml_formula_cells']={}
 for c in root.findall('.//s:c',ns):
  ref=c.attrib.get('r')
  if ref in ['B6','B7','B10','B11','D2']:
   f=c.find('s:f',ns); v=c.find('s:v',ns)
   result['xml_formula_cells'][ref]={'formula':f.text if f is not None else None,'cached_v':v.text if v is not None else None,'type':c.attrib.get('t')}
(OUT/'R12A_probe_results.json').write_text(json.dumps(result,indent=2,default=str))
print(json.dumps({k:v for k,v in result.items() if k!='inspection'},indent=2,default=str))
