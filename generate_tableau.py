import os
import pandas as pd

csv_filename = "merged_dataset_padi.csv"
if not os.path.exists(csv_filename):
    raise FileNotFoundError(f"File '{csv_filename}' tidak ditemukan di direktori ini.")

df = pd.read_csv(csv_filename)
print(f"Dataset terbaca: {len(df)} baris, {len(df.columns)} kolom.")

# 1. Deteksi nama kolom asli di CSV secara otomatis
def find_col(keywords):
    for col in df.columns:
        if any(kw in col.lower().strip() for kw in keywords):
            return col
    return None

c_tahun = find_col(["tahun", "year"])
c_prov = find_col(["provinsi", "province", "prov"])
c_pulau = find_col(["pulau", "island", "wilayah", "region"])
c_luas = find_col(["luas"])
c_prod = find_col(["produksi_ton", "produksi"])
c_penduduk = find_col(["penduduk"])
c_lat = find_col(["lat"])
c_lon = find_col(["lon", "lng"])
c_komp = find_col(["komparabel"])
c_kapita_val = find_col(["per_kapita_valid", "kapita_valid"])

# 2. Bangun definisi <column> XML otomatis sesuai seluruh kolom asli di CSV
relation_cols_xml = []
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
    relation_cols_xml.append(
        f"            <column datatype='{t_type}' name='{col}' ordinal='{idx}' />"
    )
relation_cols_str = "\n".join(relation_cols_xml)

# 3. Bangun Calculated Fields dinamis sesuai nama kolom asli
calc_fields_ds = []
if c_prod and c_luas:
    calc_fields_ds.append(f"""      <column caption='Produktivitas Agregat (ku/ha)' datatype='real' name='[Calc_Produktivitas_Agregat]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='(SUM([{c_prod}]) * 10) / SUM([{c_luas}])' />
      </column>""")
if c_prod and c_penduduk:
    if c_kapita_val:
        formula_pk = f"SUM(IIF([{c_kapita_val}], [{c_prod}], NULL)) / SUM(IIF([{c_kapita_val}], [{c_penduduk}], NULL))"
    else:
        formula_pk = f"SUM([{c_prod}]) / SUM([{c_penduduk}])"
    calc_fields_ds.append(f"""      <column caption='Produksi per Kapita Agregat (kg/jiwa)' datatype='real' name='[Calc_Per_Kapita_Agregat]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='{formula_pk}' />
      </column>""")
if c_prod:
    calc_fields_ds.append(f"""      <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([{c_prod}]) / 1000000' />
      </column>""")
if c_luas:
    calc_fields_ds.append(f"""      <column caption='Luas Panen (Juta Ha)' datatype='real' name='[Calc_Luas_Juta_Ha]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([{c_luas}]) / 1000000' />
      </column>""")
if c_komp:
    calc_fields_ds.append(f"""      <column caption='Status Pemekaran Papua' datatype='string' name='[Calc_Status_Papua]' role='dimension' type='nominal'>
        <calculation class='tableau' formula='IF [{c_komp}] THEN &quot;Komparabel (2021-2025)&quot; ELSE &quot;DOB Papua (Mulai 2023)&quot; END' />
      </column>""")

calc_fields_ds_str = "\n".join(calc_fields_ds)

# Geo roles
geo_roles = []
if c_prov:
    geo_roles.append(f"      <column datatype='string' name='[{c_prov}]' role='dimension' semantic-role='[State].[Name]' type='nominal' />")
if c_lat:
    geo_roles.append(f"      <column datatype='real' name='[{c_lat}]' role='measure' semantic-role='[Geographical].[Latitude]' type='quantitative' />")
if c_lon:
    geo_roles.append(f"      <column datatype='real' name='[{c_lon}]' role='measure' semantic-role='[Geographical].[Longitude]' type='quantitative' />")
if c_tahun:
    geo_roles.append(f"      <column datatype='integer' name='[{c_tahun}]' role='dimension' type='quantitative' />")
geo_roles_str = "\n".join(geo_roles)

# 4. XML Workbook lengkap dengan dependency sinkron di setiap worksheet
twb_xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook original-version='18.1' source-build='2024.1.0 (20241.24.0312.1100)' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <preferences>
    <preference name='ui.encoding.shelf.height' value='24' />
    <preference name='ui.shelf.height' value='26' />
  </preferences>
  <datasources>
    <datasource caption='merged_dataset_padi' inline='true' name='federated.padi_bps' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='merged_dataset_padi' name='textscan.padi'>
            <connection class='textscan' directory='.' filename='{csv_filename}' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.padi' name='{csv_filename}' table='[merged_dataset_padi#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
{relation_cols_str}
          </columns>
        </relation>
      </connection>
      <aliases enabled='yes' />
{calc_fields_ds_str}
{geo_roles_str}
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
    </datasource>
  </datasources>

  <worksheets>
    <worksheet name='Q1_Tren_Produksi_Nasional'>
      <table>
        <view>
          <datasources>
            <datasource caption='merged_dataset_padi' name='federated.padi_bps' />
          </datasources>
          <datasource-dependencies datasource='federated.padi_bps'>
            <column datatype='integer' name='[{c_tahun}]' role='dimension' type='quantitative' />
            <column datatype='real' name='[{c_prod}]' role='measure' type='quantitative' />
            <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([{c_prod}]) / 1000000' />
            </column>
            <column-instance column='[{c_tahun}]' derivation='None' name='[none:{c_tahun}:ok]' pivot='key' type='ordinal' />
            <column-instance column='[Calc_Produksi_Juta_Ton]' derivation='User' name='[usr:Calc_Produksi_Juta_Ton:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view>
              <breakdown value='auto' />
            </view>
            <mark class='Line' />
          </pane>
        </panes>
        <rows>[federated.padi_bps].[usr:Calc_Produksi_Juta_Ton:qk]</rows>
        <cols>[federated.padi_bps].[none:{c_tahun}:ok]</cols>
      </table>
    </worksheet>

    <worksheet name='Q2_Kontribusi_Pulau'>
      <table>
        <view>
          <datasources>
            <datasource caption='merged_dataset_padi' name='federated.padi_bps' />
          </datasources>
          <datasource-dependencies datasource='federated.padi_bps'>
            <column datatype='string' name='[{c_pulau}]' role='dimension' type='nominal' />
            <column datatype='real' name='[{c_prod}]' role='measure' type='quantitative' />
            <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([{c_prod}]) / 1000000' />
            </column>
            <column-instance column='[{c_pulau}]' derivation='None' name='[none:{c_pulau}:nk]' pivot='key' type='nominal' />
            <column-instance column='[Calc_Produksi_Juta_Ton]' derivation='User' name='[usr:Calc_Produksi_Juta_Ton:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view>
              <breakdown value='auto' />
            </view>
            <mark class='Bar' />
          </pane>
        </panes>
        <rows>[federated.padi_bps].[none:{c_pulau}:nk]</rows>
        <cols>[federated.padi_bps].[usr:Calc_Produksi_Juta_Ton:qk]</cols>
      </table>
    </worksheet>

    <worksheet name='Q3_Produksi_Per_Provinsi'>
      <table>
        <view>
          <datasources>
            <datasource caption='merged_dataset_padi' name='federated.padi_bps' />
          </datasources>
          <datasource-dependencies datasource='federated.padi_bps'>
            <column datatype='string' name='[{c_prov}]' role='dimension' type='nominal' />
            <column datatype='real' name='[{c_prod}]' role='measure' type='quantitative' />
            <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([{c_prod}]) / 1000000' />
            </column>
            <column-instance column='[{c_prov}]' derivation='None' name='[none:{c_prov}:nk]' pivot='key' type='nominal' />
            <column-instance column='[Calc_Produksi_Juta_Ton]' derivation='User' name='[usr:Calc_Produksi_Juta_Ton:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view>
              <breakdown value='auto' />
            </view>
            <mark class='Bar' />
          </pane>
        </panes>
        <rows>[federated.padi_bps].[none:{c_prov}:nk]</rows>
        <cols>[federated.padi_bps].[usr:Calc_Produksi_Juta_Ton:qk]</cols>
      </table>
    </worksheet>
  </worksheets>

  <dashboards>
    <dashboard name='Executive_Dashboard_Padi'>
      <size maxheight='800' maxwidth='1300' minheight='800' minwidth='1300' />
      <zones>
        <zone h='100000' id='1' type-v2='layout-basic' w='100000' x='0' y='0'>
          <zone h='50000' id='2' name='Q1_Tren_Produksi_Nasional' w='50000' x='0' y='0' />
          <zone h='50000' id='3' name='Q2_Kontribusi_Pulau' w='50000' x='50000' y='0' />
          <zone h='50000' id='4' name='Q3_Produksi_Per_Provinsi' w='100000' x='0' y='50000' />
        </zone>
      </zones>
    </dashboard>
  </dashboards>
</workbook>
"""

output_twb = "dashboard_padi.twb"
with open(output_twb, "w", encoding="utf-8") as f:
    f.write(twb_xml)

print(f"SUKSES: '{output_twb}' berhasil dibuat dengan {len(df.columns)} kolom asli & Calculated Fields sinkron.")