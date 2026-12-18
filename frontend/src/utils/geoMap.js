/**
 * 数据国名 -> ECharts 世界地图国名
 * --------------------------------
 * 世界地图 world.json 用的是英文缩写（Czech Rep. / Dem. Rep. Congo / St. Vin. and Gren.），
 * 而人口数据用的是联合国全称。不映射的话，这些国家在地图上会是"无数据"的空白色块，
 * 其中包含美国、朝鲜、韩国这些人口大国，必须逐一核对。
 *
 * 命中的 165 个不需要写在这里（同名直接匹配）。
 */
export const GEO_NAME_MAP = {
  // ---- 美洲 ----
  'United States of America': 'United States',
  'Antigua and Barbuda': 'Antigua and Barb.',
  'Dominican Republic': 'Dominican Rep.',
  'Saint Kitts and Nevis': 'Saint Kitts and Nevis',
  'Saint Vincent and the Grenadines': 'St. Vin. and Gren.',
  'The Bahamas': 'Bahamas',

  // ---- 欧洲 ----
  'Czech Republic': 'Czech Rep.',
  'Bosnia and Herzegovina': 'Bosnia and Herz.',
  'Republic of Serbia': 'Serbia',
  'Kosovo': 'Kosovo',
  'San Marino': 'San Marino',
  'Monaco': 'Monaco',

  // ---- 亚洲 ----
  'South Korea': 'Korea',
  'North Korea': 'Dem. Rep. Korea',
  'Laos': 'Lao PDR',
  'Maldives': 'Maldives',
  'East Timor': 'Timor-Leste',

  // ---- 非洲 ----
  'Central African Republic': 'Central African Rep.',
  'Democratic Republic of the Congo': 'Dem. Rep. Congo',
  'Republic of the Congo': 'Congo',
  'Equatorial Guinea': 'Eq. Guinea',
  'Guinea Bissau': 'Guinea-Bissau',
  'Ivory Coast': "Côte d'Ivoire",
  'Sao Tome and Principe': 'São Tomé and Principe',
  'South Sudan': 'S. Sudan',
  'United Republic of Tanzania': 'Tanzania',

  // ---- 大洋洲 ----
  // Marshall Islands / Nauru / Tuvalu 在世界地图里没有可见形状（太小），
  // 保留原名即可，它们不会出现在地图上，但统计和别的图表不受影响。
  'Micronesia (country)': 'Micronesia',
  'Solomon Islands': 'Solomon Is.',
}

/**
 * 把数据里的英文国名换算成地图需要的名字。
 * 没命中的原样返回（165 个同名国家走这条路）。
 */
export function toGeoName(name) {
  return GEO_NAME_MAP[name] || name
}