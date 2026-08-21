# LUCAS Dataset Audit

Raw file used: `data/external/lucas2015/LUCAS2015_topsoildata_20200323/LUCAS_Topsoil_2015_20200323-shapefile/LUCAS_Topsoil_2015_20200323.shp`

SOC column detected: `OC`  
SOC unit: `g kg-1 organic carbon (OC)`  
Raw records: 21859  
Selected-country records: 7936  
Primary subset: agricultural (4980 records)

## Selected Countries

| country   |   count |
|:----------|--------:|
| AT        |     543 |
| DE        |    1687 |
| ES        |    4027 |
| PT        |     447 |
| RO        |    1085 |
| SI        |     147 |

## Agricultural Subset Counts

Filtering rule: Included records whose land-cover/use descriptions contain: cropland, arable, crop, cereals, maize, rice, permanent crop, orchard, vineyard, olive, agriculture, agricultural.

| country   |   count |
|:----------|--------:|
| AT        |     285 |
| DE        |    1226 |
| ES        |    2413 |
| PT        |     203 |
| RO        |     811 |
| SI        |      42 |

## SOC Distribution

| index   |   OC_g_kg |
|:--------|----------:|
| count   | 4980      |
| mean    |   21.5885 |
| std     |   28.6502 |
| min     |    0.1    |
| 5%      |    4.6    |
| 25%     |   10.1    |
| 50%     |   15.3    |
| 75%     |   23.8    |
| 95%     |   54      |
| max     |  534.8    |

## Missingness Top 25

| column      |   missing_fraction |
|:------------|-------------------:|
| Clay        |           0.836948 |
| Sand        |           0.836948 |
| Silt        |           0.836948 |
| Coarse      |           0.836948 |
| Point_ID    |           0        |
| NUTS_1      |           0        |
| _land_cover |           0        |
| _country    |           0        |
| _soc        |           0        |
| _lat        |           0        |
| _lon        |           0        |
| LU1_Desc    |           0        |
| LC1_Desc    |           0        |
| LC0_Desc    |           0        |
| NUTS_3      |           0        |
| NUTS_2      |           0        |
| LU          |           0        |
| NUTS_0      |           0        |
| LC          |           0        |
| K           |           0        |
| N           |           0        |
| P           |           0        |
| CaCO3       |           0        |
| OC          |           0        |
| EC          |           0        |

## Filtering Rules

1. Detect SOC, country and coordinate columns from authorised LUCAS metadata/table headers.
2. Restrict countries to ES, PT, AT, DE, RO and SI.
3. Remove records with missing SOC or coordinates only for modelling; audit counts retain pre-filter totals.
4. Use agricultural subset only when land-cover/use descriptions are available; category codes are not guessed.
