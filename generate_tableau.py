import os
import pandas as pd

# Pastikan file CSV tersedia di folder yang sama
csv_filename = "merged_dataset_padi.csv"
if not os.path.exists(csv_filename):
    raise FileNotFoundError(
        f"File '{csv_filename}' tidak ditemukan di folder ini. "
        "Pastikan hasil export dari notebook sudah disimpan dengan nama tersebut."
    )

# Baca header untuk verifikasi kolom
df = pd.read_csv(csv_filename)
print(f"Dataset terbaca: {len(df)} baris, {len(df.columns)} kolom.")

twb_xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook source-build='2024.1.0 (20241.24.0312.1100)' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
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
        <relation connection='textscan.padi' name='merged_dataset_padi.csv' table='[merged_dataset_padi#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='integer' name='tahun' ordinal='0' />
            <column datatype='string' name='kode_prov' ordinal='1' />
            <column datatype='string' name='provinsi' ordinal='2' />
            <column datatype='string' name='pulau' ordinal='3' />
            <column datatype='real' name='luas_panen_ha' ordinal='4' />
            <column datatype='real' name='produksi_ton' ordinal='5' />
            <column datatype='real' name='produktivitas_ku_ha' ordinal='6' />
            <column datatype='real' name='penduduk_ribu' ordinal='7' />
            <column datatype='real' name='produksi_per_kapita_kg' ordinal='8' />
            <column datatype='real' name='latitude' ordinal='9' />
            <column datatype='real' name='longitude' ordinal='10' />
            <column datatype='boolean' name='prov_komparabel' ordinal='11' />
            <column datatype='boolean' name='per_kapita_valid' ordinal='12' />
          </columns>
        </relation>
      </connection>
      <aliases enabled='yes' />

      <!-- Calculated Fields Sesuai Metodologi Notebook -->
      <column caption='Produktivitas Agregat (ku/ha)' datatype='real' name='[Calc_Produktivitas_Agregat]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='(SUM([produksi_ton]) * 10) / SUM([luas_panen_ha])' />
      </column>
      <column caption='Produksi per Kapita Agregat (kg/jiwa)' datatype='real' name='[Calc_Per_Kapita_Agregat]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM(IIF([per_kapita_valid], [produksi_ton], NULL)) / SUM(IIF([per_kapita_valid], [penduduk_ribu], NULL))' />
      </column>
      <column caption='Kontribusi Produksi Nasional (%)' datatype='real' name='[Calc_Kontribusi_Nasional]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([produksi_ton]) / TOTAL(SUM([produksi_ton]))' />
      </column>
      <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([produksi_ton]) / 1000000' />
      </column>
      <column caption='Luas Panen (Juta Ha)' datatype='real' name='[Calc_Luas_Juta_Ha]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([luas_panen_ha]) / 1000000' />
      </column>
      <column caption='Status Pemekaran Papua' datatype='string' name='[Calc_Status_Papua]' role='dimension' type='nominal'>
        <calculation class='tableau' formula='IF [prov_komparabel] THEN &quot;Komparabel (2021-2025)&quot; ELSE &quot;DOB Papua (Mulai 2023)&quot; END' />
      </column>

      <!-- Geolocation Roles -->
      <column datatype='string' name='[provinsi]' role='dimension' semantic-role='[State].[Name]' type='nominal' />
      <column datatype='real' name='[latitude]' role='measure' semantic-role='[Geographical].[Latitude]' type='quantitative' />
      <column datatype='real' name='[longitude]' role='measure' semantic-role='[Geographical].[Longitude]' type='quantitative' />
      <column datatype='integer' name='[tahun]' role='dimension' type='quantitative' />
    </datasource>
  </datasources>

  <worksheets>
    <!-- Sheet 1: Tren Nasional (Q1) -->
    <worksheet name='Q1_Tren_Produksi_Nasional'>
      <table>
        <view>
          <datasources>
            <datasource caption='merged_dataset_padi' name='federated.padi_bps' />
          </datasources>
          <datasource-dependencies datasource='federated.padi_bps'>
            <column datatype='integer' name='[tahun]' role='dimension' type='quantitative' />
            <column datatype='real' name='[produksi_ton]' role='measure' type='quantitative' />
            <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([produksi_ton]) / 1000000' />
            </column>
            <column-instance column='[tahun]' derivation='None' name='[none:tahun:ok]' pivot='key' type='ordinal' />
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
        <cols>[federated.padi_bps].[none:tahun:ok]</cols>
      </table>
    </worksheet>

    <!-- Sheet 2: Kontribusi per Pulau (Q2) -->
    <worksheet name='Q2_Kontribusi_Pulau'>
      <table>
        <view>
          <datasources>
            <datasource caption='merged_dataset_padi' name='federated.padi_bps' />
          </datasources>
          <datasource-dependencies datasource='federated.padi_bps'>
            <column datatype='string' name='[pulau]' role='dimension' type='nominal' />
            <column datatype='real' name='[produksi_ton]' role='measure' type='quantitative' />
            <column caption='Produksi (Juta Ton)' datatype='real' name='[Calc_Produksi_Juta_Ton]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([produksi_ton]) / 1000000' />
            </column>
            <column-instance column='[pulau]' derivation='None' name='[none:pulau:nk]' pivot='key' type='nominal' />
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
        <rows>[federated.padi_bps].[none:pulau:nk]</rows>
        <cols>[federated.padi_bps].[usr:Calc_Produktivitas_Agregat:qk]</cols>
      </table>
    </worksheet>

    <!-- Sheet 3: Peta Sebaran Provinsi (Q3 & Q4) -->
    <worksheet name='Q3_Peta_Produksi_Provinsi'>
      <table>
        <view>
          <datasources>
            <datasource caption='merged_dataset_padi' name='federated.padi_bps' />
          </datasources>
          <datasource-dependencies datasource='federated.padi_bps'>
            <column datatype='string' name='[provinsi]' role='dimension' semantic-role='[State].[Name]' type='nominal' />
            <column datatype='real' name='[latitude]' role='measure' semantic-role='[Geographical].[Latitude]' type='quantitative' />
            <column datatype='real' name='[longitude]' role='measure' semantic-role='[Geographical].[Longitude]' type='quantitative' />
            <column datatype='real' name='[produksi_ton]' role='measure' type='quantitative' />
            <column-instance column='[provinsi]' derivation='None' name='[none:provinsi:nk]' pivot='key' type='nominal' />
            <column-instance column='[latitude]' derivation='Avg' name='[avg:latitude:qk]' pivot='key' type='quantitative' />
            <column-instance column='[longitude]' derivation='Avg' name='[avg:longitude:qk]' pivot='key' type='quantitative' />
            <column-instance column='[produksi_ton]' derivation='Sum' name='[sum:produksi_ton:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view>
              <breakdown value='auto' />
            </view>
            <mark class='Circle' />
            <encodings>
              <lod column='[federated.padi_bps].[none:provinsi:nk]' />
              <size column='[federated.padi_bps].[sum:produksi_ton:qk]' />
              <color column='[federated.padi_bps].[sum:produksi_ton:qk]' />
            </encodings>
          </pane>
        </panes>
        <rows>[federated.padi_bps].[avg:latitude:qk]</rows>
        <cols>[federated.padi_bps].[avg:longitude:qk]</cols>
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
          <zone h='50000' id='4' name='Q3_Peta_Produksi_Provinsi' w='100000' x='0' y='50000' />
        </zone>
      </zones>
    </dashboard>
  </dashboards>
</workbook>
"""

output_twb = "dashboard_padi.twb"
with open(output_twb, "w", encoding="utf-8") as f:
    f.write(twb_xml)

print(f"Berhasil membuat '{output_twb}'. Silakan buka langsung di Tableau Desktop / Public.")