import os
import pandas as pd

csv_filename = "merged_dataset_padi.csv"
if not os.path.exists(csv_filename):
    raise FileNotFoundError(f"File '{csv_filename}' tidak ditemukan di direktori kerja.")

df = pd.read_csv(csv_filename)
print(f"Dataset terbaca: {len(df)} baris, {len(df.columns)} kolom.")

def pick_col(exact_candidates, partial_keywords):
    cols_lower = {c.lower().strip(): c for c in df.columns}
    for cand in exact_candidates:
        if cand.lower() in cols_lower:
            return cols_lower[cand.lower()]
    for col in df.columns:
        if any(kw in col.lower() for kw in partial_keywords):
            return col
    return None

c_tahun = pick_col(["tahun", "year"], ["tahun", "year"])
c_prov = pick_col(["provinsi", "province"], ["provinsi", "prov"])
c_pulau = pick_col(["pulau", "island", "region"], ["pulau", "region"])
c_luas = pick_col(["luas_panen_ha", "luas_panen"], ["luas"])
c_prod = pick_col(["produksi_ton", "produksi"], ["produksi_ton", "produksi"])
c_penduduk = pick_col(["penduduk_ribu", "penduduk"], ["penduduk"])
c_lat = pick_col(["latitude", "lat"], ["lat"])
c_lon = pick_col(["longitude", "lon", "lng"], ["lon", "lng"])
c_komp = pick_col(["prov_komparabel"], ["komparabel"])
c_kap_val = pick_col(["per_kapita_valid"], ["per_kapita_valid", "kapita_valid"])

# Bangun definisi kolom asli CSV
relation_cols = []
for idx, col in enumerate(df.columns):
    dtype = df[col].dtype
    if pd.api.types.is_bool_dtype(dtype):
        t_type = "boolean"
    elif pd.api.types.is_integer_dtype(dtype):
        t_type = "integer"
    elif pd.api.types.is_float_dtype(dtype):
        t_type = "real"
    else:
        t_type = "string"
    relation_cols.append(f"            <column datatype='{t_type}' name='{col}' ordinal='{idx}' />")
relation_cols_xml = "\n".join(relation_cols)

# Bangun Calculated Fields
calc_list = []
if c_prod and c_luas:
    calc_list.append(f"""      <column caption='Produktivitas Agregat (ku/ha)' datatype='real' name='[Calc_Produktivitas_Agregat]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='(SUM([{c_prod}]) * 10) / SUM([{c_luas}])' />
      </column>""")

if c_prod and c_penduduk:
    pk_formula = (
        f"SUM(IIF([{c_kap_val}], [{c_prod}], NULL)) / SUM(IIF([{c_kap_val}], [{c_penduduk}], NULL))"
        if c_kap_val
        else f"SUM([{c_prod}]) / SUM([{c_penduduk}])"
    )
    calc_list.append(f"""      <column caption='Produksi per Kapita Agregat (kg/jiwa)' datatype='real' name='[Calc_Per_Kapita_Agregat]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='{pk_formula}' />
      </column>""")

if c_prod:
    calc_list.append(f"""      <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([{c_prod}]) / 1000000' />
      </column>""")

if c_luas:
    calc_list.append(f"""      <column caption='Luas Panen (Juta Ha)' datatype='real' name='[Calc_Luas_Juta_Ha]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([{c_luas}]) / 1000000' />
      </column>""")

if c_komp:
    calc_list.append(f"""      <column caption='Status Pemekaran Papua' datatype='string' name='[Calc_Status_Papua]' role='dimension' type='nominal'>
        <calculation class='tableau' formula='IF [{c_komp}] THEN &quot;Komparabel (2021-2025)&quot; ELSE &quot;DOB Papua (Mulai 2023)&quot; END' />
      </column>""")

calc_xml = "\n".join(calc_list)

# Geo & Dimension roles
roles = []
if c_prov:
    roles.append(f"      <column datatype='string' name='[{c_prov}]' role='dimension' semantic-role='[State].[Name]' type='nominal' />")
if c_lat:
    roles.append(f"      <column datatype='real' name='[{c_lat}]' role='measure' semantic-role='[Geographical].[Latitude]' type='quantitative' />")
if c_lon:
    roles.append(f"      <column datatype='real' name='[{c_lon}]' role='measure' semantic-role='[Geographical].[Longitude]' type='quantitative' />")
if c_tahun:
    roles.append(f"      <column datatype='integer' name='[{c_tahun}]' role='dimension' type='quantitative' />")
roles_xml = "\n".join(roles)

# 1. Buat Tableau Data Source (.tds) — 100% bebas error XML parser Tableau
tds_xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<datasource formatted-name='Padi_BPS_2021_2025' inline='true' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <connection class='federated'>
    <named-connections>
      <named-connection caption='merged_dataset_padi' name='textscan.padi'>
        <connection class='textscan' directory='.' filename='{csv_filename}' password='' server='' />
      </named-connection>
    </named-connections>
    <relation connection='textscan.padi' name='{csv_filename}' table='[merged_dataset_padi#csv]' type='table'>
      <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
{relation_cols_xml}
      </columns>
    </relation>
  </connection>
  <aliases enabled='yes' />
{calc_xml}
{roles_xml}
</datasource>
"""

with open("Padi_BPS_2021_2025.tds", "w", encoding="utf-8") as f:
    f.write(tds_xml)

# 2. Buat Workbook (.twb) minimal dengan 1 worksheet kosong yang sudah terhubung ke datasource & Calculated Fields
twb_xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <datasources>
    <datasource caption='Padi_BPS_2021_2025' inline='true' name='federated.padi_bps' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='merged_dataset_padi' name='textscan.padi'>
            <connection class='textscan' directory='.' filename='{csv_filename}' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.padi' name='{csv_filename}' table='[merged_dataset_padi#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
{relation_cols_xml}
          </columns>
        </relation>
      </connection>
      <aliases enabled='yes' />
{calc_xml}
{roles_xml}
    </datasource>
  </datasources>
  <worksheets>
    <worksheet name='Analisis_Padi_BPS'>
      <table>
        <view>
          <datasources>
            <datasource caption='Padi_BPS_2021_2025' name='federated.padi_bps' />
          </datasources>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view>
              <breakdown value='auto' />
            </view>
            <mark class='Automatic' />
          </pane>
        </panes>
        <rows />
        <cols />
      </table>
    </worksheet>
  </worksheets>
</workbook>
"""

with open("dashboard_padi.twb", "w", encoding="utf-8") as f:
    f.write(twb_xml)

print("SUKSES: 'Padi_BPS_2021_2025.tds' dan 'dashboard_padi.twb' berhasil dibuat tanpa XML view kompleks.")