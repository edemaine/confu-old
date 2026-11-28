import pyweb.HTML as HTML
import IndentForm

country_abbreviations = {
  "USA": "United States",
  "The Netherlands": "Netherlands",
  "England": "United Kingdom",
  "Republic of Korea": "Korea, Republic of",
  "South Korea": "Korea, Republic of",
  "Democratic People's Republic of Korea": "Korea, Democratic People's Republic",
  "North Korea": "Korea, Democratic People's Republic",
  "Russia": "Russian Federation",
  "Slovakia": "Slovak Republic",
  "Scotland": "United Kingdom",
  "Wales": "United Kingdom",
  "Northern Ireland": "United Kingdom",
  "Vatican City": "Holy See (Vatican City State)",
  "Croatia": "Croatia/Hrvatska",
  "The Former Yugoslav Republic of Macedonia": "Macedonia, The Former Yugoslav Republic of",
  "Macedonia": "Macedonia, The Former Yugoslav Republic of",
  "Republic of Moldova": "Moldova, Republic of",
  "Moldova": "Moldova, Republic of",
}

tld_to_country = {
  'ac': "Ascension Island",
  'ad': "Andorra",
  'ae': "United Arab Emirates",
  'af': "Afghanistan",
  'ag': "Antigua and Barbuda",
  'ai': "Anguilla",
  'al': "Albania",
  'am': "Armenia",
  'an': "Netherlands Antilles",
  'ao': "Angola",
  'aq': "Antarctica",
  'ar': "Argentina",
  'as': "American Samoa",
  'at': "Austria",
  'au': "Australia",
  'aw': "Aruba",
  'az': "Azerbaijan",
  'ax': "Aland Islands",
  'ba': "Bosnia and Herzegovina",
  'bb': "Barbados",
  'bd': "Bangladesh",
  'be': "Belgium",
  'bf': "Burkina Faso",
  'bg': "Bulgaria",
  'bh': "Bahrain",
  'bi': "Burundi",
  'bj': "Benin",
  'bm': "Bermuda",
  'bn': "Brunei Darussalam",
  'bo': "Bolivia",
  'br': "Brazil",
  'bs': "Bahamas",
  'bt': "Bhutan",
  'bv': "Bouvet Island",
  'bw': "Botswana",
  'by': "Belarus",
  'bz': "Belize",
  'ca': "Canada",
  'cc': "Cocos (Keeling) Islands",
  'cd': "Congo, The Democratic Republic of the",
  'cf': "Central African Republic",
  'cg': "Congo, Republic of",
  'ch': "Switzerland",
  'ci': "Cote d'Ivoire",
  'ck': "Cook Islands",
  'cl': "Chile",
  'cm': "Cameroon",
  'cn': "China",
  'co': "Colombia",
  'cr': "Costa Rica",
  'cs': "Serbia and Montenegro",
  'cu': "Cuba",
  'cv': "Cape Verde",
  'cx': "Christmas Island",
  'cy': "Cyprus",
  'cz': "Czech Republic",
  'de': "Germany",
  'dj': "Djibouti",
  'dk': "Denmark",
  'dm': "Dominica",
  'do': "Dominican Republic",
  'dz': "Algeria",
  'ec': "Ecuador",
  'ee': "Estonia",
  'eg': "Egypt",
  'eh': "Western Sahara",
  'er': "Eritrea",
  'es': "Spain",
  'et': "Ethiopia",
  'eu': "European Union",
  'fi': "Finland",
  'fj': "Fiji",
  'fk': "Falkland Islands (Malvinas)",
  'fm': "Micronesia, Federal State of",
  'fo': "Faroe Islands",
  'fr': "France",
  'ga': "Gabon",
  'gb': "United Kingdom",
  'gd': "Grenada",
  'ge': "Georgia",
  'gf': "French Guiana",
  'gg': "Guernsey",
  'gh': "Ghana",
  'gi': "Gibraltar",
  'gl': "Greenland",
  'gm': "Gambia",
  'gn': "Guinea",
  'gp': "Guadeloupe",
  'gq': "Equatorial Guinea",
  'gr': "Greece",
  'gs': "South Georgia and the South Sandwich Islands",
  'gt': "Guatemala",
  'gu': "Guam",
  'gw': "Guinea-Bissau",
  'gy': "Guyana",
  'hk': "Hong Kong",
  'hm': "Heard and McDonald Islands",
  'hn': "Honduras",
  'hr': "Croatia/Hrvatska",
  'ht': "Haiti",
  'hu': "Hungary",
  'id': "Indonesia",
  'ie': "Ireland",
  'il': "Israel",
  'im': "Isle of Man",
  'in': "India",
  'io': "British Indian Ocean Territory",
  'iq': "Iraq",
  'ir': "Iran, Islamic Republic of",
  'is': "Iceland",
  'it': "Italy",
  'je': "Jersey",
  'jm': "Jamaica",
  'jo': "Jordan",
  'jp': "Japan",
  'ke': "Kenya",
  'kg': "Kyrgyzstan",
  'kh': "Cambodia",
  'ki': "Kiribati",
  'km': "Comoros",
  'kn': "Saint Kitts and Nevis",
  'kp': "Korea, Democratic People's Republic",
  'kr': "Korea, Republic of",
  'kw': "Kuwait",
  'ky': "Cayman Islands",
  'kz': "Kazakhstan",
  'la': "Lao People's Democratic Republic",
  'lb': "Lebanon",
  'lc': "Saint Lucia",
  'li': "Liechtenstein",
  'lk': "Sri Lanka",
  'lr': "Liberia",
  'ls': "Lesotho",
  'lt': "Lithuania",
  'lu': "Luxembourg",
  'lv': "Latvia",
  'ly': "Libyan Arab Jamahiriya",
  'ma': "Morocco",
  'mc': "Monaco",
  'md': "Moldova, Republic of",
  'mg': "Madagascar",
  'mh': "Marshall Islands",
  'mk': "Macedonia, The Former Yugoslav Republic of",
  'ml': "Mali",
  'mm': "Myanmar",
  'mn': "Mongolia",
  'mo': "Macau",
  'mp': "Northern Mariana Islands",
  'mq': "Martinique",
  'mr': "Mauritania",
  'ms': "Montserrat",
  'mt': "Malta",
  'mu': "Mauritius",
  'mv': "Maldives",
  'mw': "Malawi",
  'mx': "Mexico",
  'my': "Malaysia",
  'mz': "Mozambique",
  'na': "Namibia",
  'nc': "New Caledonia",
  'ne': "Niger",
  'nf': "Norfolk Island",
  'ng': "Nigeria",
  'ni': "Nicaragua",
  'nl': "Netherlands",
  'no': "Norway",
  'np': "Nepal",
  'nr': "Nauru",
  'nu': "Niue",
  'nz': "New Zealand",
  'om': "Oman",
  'pa': "Panama",
  'pe': "Peru",
  'pf': "French Polynesia",
  'pg': "Papua New Guinea",
  'ph': "Philippines",
  'pk': "Pakistan",
  'pl': "Poland",
  'pm': "Saint Pierre and Miquelon",
  'pn': "Pitcairn Island",
  'pr': "Puerto Rico",
  'ps': "Palestinian Territories",
  'pt': "Portugal",
  'pw': "Palau",
  'py': "Paraguay",
  'qa': "Qatar",
  're': "Reunion Island",
  'ro': "Romania",
  'ru': "Russian Federation",
  'rw': "Rwanda",
  'sa': "Saudi Arabia",
  'sb': "Solomon Islands",
  'sc': "Seychelles",
  'sd': "Sudan",
  'se': "Sweden",
  'sg': "Singapore",
  'sh': "Saint Helena",
  'si': "Slovenia",
  'sj': "Svalbard and Jan Mayen Islands",
  'sk': "Slovak Republic",
  'sl': "Sierra Leone",
  'sm': "San Marino",
  'sn': "Senegal",
  'so': "Somalia",
  'sr': "Suriname",
  'st': "Sao Tome and Principe",
  'sv': "El Salvador",
  'sy': "Syrian Arab Republic",
  'sz': "Swaziland",
  'tc': "Turks and Caicos Islands",
  'td': "Chad",
  'tf': "French Southern Territories",
  'tg': "Togo",
  'th': "Thailand",
  'tj': "Tajikistan",
  'tk': "Tokelau",
  'tl': "Timor-Leste",
  'tm': "Turkmenistan",
  'tn': "Tunisia",
  'to': "Tonga",
  'tp': "East Timor",
  'tr': "Turkey",
  'tt': "Trinidad and Tobago",
  'tv': "Tuvalu",
  'tw': "Taiwan",
  'tz': "Tanzania",
  'ua': "Ukraine",
  'ug': "Uganda",
  'uk': "United Kingdom",
  'um': "United States Minor Outlying Islands",
  'us': "United States",
  'uy': "Uruguay",
  'uz': "Uzbekistan",
  'va': "Holy See (Vatican City State)",
  'vc': "Saint Vincent and the Grenadines",
  've': "Venezuela",
  'vg': "Virgin Islands, British",
  'vi': "Virgin Islands, U.S.",
  'vn': "Vietnam",
  'vu': "Vanuatu",
  'wf': "Wallis and Futuna Islands",
  'ws': "Western Samoa",
  'ye': "Yemen",
  'yt': "Mayotte",
  'yu': "Yugoslavia",
  'za': "South Africa",
  'zm': "Zambia",
  'zw': "Zimbabwe",
}

def invert (x, abbreviations):
  y = dict ((value, key) for key, value in x.items ())
  y.update ((key, y[value]) for key, value in abbreviations.items ())
  return y

country_to_tld = invert (tld_to_country, country_abbreviations)

canada_province_abbreviations = {
  'Newfoundland': 'Newfoundland and Labrador',
  'Labrador': 'Newfoundland and Labrador',
}

canada_abbrev_to_province = {
  'AL': 'Alberta',
  'BC': 'British Columbia',
  'MA': 'Manitoba',
  'NB': 'New Brunswick',
  'NL': 'Newfoundland and Labrador',
  'NT': 'Northwest Territories',
  'NS': 'Nova Scotia',
  'NU': 'Nunavut',
  'ON': 'Ontario',
  'PE': 'Prince Edward Island',
  'QU': 'Quebec',
  'SA': 'Saskatchewan',
  'YU': 'Yukon',
}

canada_province_to_abbrev = \
  invert (canada_abbrev_to_province, canada_province_abbreviations)

us_state_abbreviations = {
  'D.C.': 'District of Columbia',
}

us_abbrev_to_state = {
  'AL': 'Alabama',
  'AK': 'Alaska',
  'AS': 'American Samoa',
  'AZ': 'Arizona',
  'AR': 'Arkansas',
  'CA': 'California',
  'CO': 'Colorado',
  'CT': 'Connecticut',
  'DE': 'Delaware',
  'DC': 'District of Columbia',
  'FM': 'Federated States of Micronesia',
  'FL': 'Florida',
  'GA': 'Georgia',
  'GU': 'Guam',
  'HI': 'Hawaii',
  'ID': 'Idaho',
  'IL': 'Illinois',
  'IN': 'Indiana',
  'IA': 'Iowa',
  'KS': 'Kansas',
  'KY': 'Kentucky',
  'LA': 'Louisiana',
  'ME': 'Maine',
  'MH': 'Marshall Islands',
  'MD': 'Maryland',
  'MA': 'Massachusetts',
  'MI': 'Michigan',
  'MN': 'Minnesota',
  'MS': 'Mississippi',
  'MO': 'Missouri',
  'MT': 'Montana',
  'NE': 'Nebraska',
  'NV': 'Nevada',
  'NH': 'New Hampshire',
  'NJ': 'New Jersey',
  'NM': 'New Mexico',
  'NY': 'New York',
  'NC': 'North Carolina',
  'ND': 'North Dakota',
  'MP': 'Northern Mariana Islands',
  'OH': 'Ohio',
  'OK': 'Oklahoma',
  'OR': 'Oregon',
  'PW': 'Palau',
  'PA': 'Pennsylvania',
  'PR': 'Puerto Rico',
  'RI': 'Rhode Island',
  'SC': 'South Carolina',
  'SD': 'South Dakota',
  'TN': 'Tennessee',
  'TX': 'Texas',
  'UT': 'Utah',
  'VT': 'Vermont',
  'VI': 'Virgin Islands',
  'VA': 'Virginia',
  'WA': 'Washington',
  'WV': 'West Virginia',
  'WI': 'Wisconsin',
  'WY': 'Wyoming',
  ## Military "State"
  'AE': 'Armed Forces Africa',
  'AA': 'Armed Forces Americas',  ## (except Canada)
  'AE': 'Armed Forces Canada',
  'AE': 'Armed Forces Europe',
  'AE': 'Armed Forces Middle East',
  'AP': 'Armed Forces Pacific',
}

us_state_to_abbrev = invert (us_abbrev_to_state, us_state_abbreviations)


world66_byline = \
  '[map by <A HREF="http://www.world66.com/myworld66/">MyWorld66</A>, ' \
  'distributed under ' \
  '<A HREF="http://creativecommons.org/licenses/by-sa/1.0/">Creative Commons' \
  ' Attribution-ShareAlike 1.0 License</A>]'

def world66_map (urlform, size, extract, abbreviate):
  def make_map (wheres):
    if isinstance (wheres, str): wheres = [wheres]
    parts = [extract (where) for where in wheres]
    unknown = [part for part in parts if part not in abbreviate]
    unknown = sorted (set (unknown))  ## remove duplicates
    parts = [abbreviate[part] for part in parts if part in abbreviate]
    if not parts:
      return '', size, unknown
    parts = sorted (set (parts))  ## remove duplicates
    return urlform % ''.join (parts).upper (), size, unknown
  return make_map

def cleanup_where (where):
  if isinstance (where, tuple) and len (where) == 2:
    where = where[0]
  if isinstance (where, str):
    where = [x.strip () for x in where.split (',')]
  return where

def extract_country (where):
  return where[-1].strip ()

world66_world_map_urlform = \
  'http://www.world66.com/myworld66/visitedCountries/worldmap?visited=%s'
world66_world_map_size = (600, 300)
world66_world_map = world66_map (
  world66_world_map_urlform, world66_world_map_size,
  extract_country, country_to_tld)

def extract_canada_province (where):
  if country_to_tld.get (where[-1].strip ()) != 'ca' or len (where) < 2:
    return where[-1].strip ()
  else:
    return where[-2].strip ()

world66_canada_map_urlform = \
  'http://www.world66.com/myworld66/visitedCanadianStates/countrymap?visited=%s'
world66_canada_map_size = (580, 300)
world66_canada_map = world66_map (
  world66_canada_map_urlform, world66_canada_map_size,
  extract_canada_province, canada_province_to_abbrev)

def extract_us_state (where):
  if country_to_tld.get (where[-1].strip ()) != 'us' or len (where) < 2:
    return where[-1].strip ()
  else:
    return where[-2].strip ()

world66_us_map_urlform = \
  'http://www.world66.com/myworld66/visitedStates/statemap?visited=%s'
world66_us_map_size = (580, 300)
world66_us_map = world66_map (
  world66_us_map_urlform, world66_us_map_size,
  extract_us_state, us_state_to_abbrev)

world66_europe_abbrev_to_country = {
  "AL": 'Albania',
  "AN": 'Andorra',
  "AR": 'Armenia',
  "AU": 'Austria',
  "AZ": 'Azerbaijan',
  "BL": 'Belarus',
  "BE": 'Belgium',
  "BH": 'Bosnia and Herzegovina',
  "BU": 'Bulgaria',
  "CR": 'Croatia',
  "CY": 'Cyprus',
  "CZ": 'Czech Republic',
  "DK": 'Denmark',
  "EN": 'England',
  "ES": 'Estonia',
  "FI": 'Finland',
  "FR": 'France',
  "GG": 'Georgia',
  "GE": 'Germany',
  "GR": 'Greece',
  "HU": 'Hungary',
  "IC": 'Iceland',
  "IE": 'Ireland',
  "IT": 'Italy',
  "LE": 'Latvia',
  "LT": 'Liechtenstein',
  "LI": 'Lithuania',
  "LU": 'Luxembourg',
  "MA": 'Macedonia',
  "ML": 'Malta',
  "MO": 'Moldova',
  "MC": 'Monaco',
  "NL": 'Netherlands',
  "NI": 'Northern Ireland',
  "NO": 'Norway',
  "PO": 'Poland',
  "PT": 'Portugal',
  "RO": 'Romania',
  "RU": 'Russia',
  "SA": 'San Marino',
  "SC": 'Scotland',
  "SM": 'Serbia and Montenegro',
  "SL": 'Slovenia',
  "SV": 'Slovakia',
  "SP": 'Spain',
  "SE": 'Sweden',
  "SW": 'Switzerland',
  "TU": 'Turkey',
  "UK": 'Ukraine',
  "VC": 'Vatican City',
  "WA": 'Wales',
}
world66_europe_country_to_abbrev = \
  invert (world66_europe_abbrev_to_country, {})
world66_europe_countries = set (
  country_to_tld[value]
  for value in world66_europe_country_to_abbrev.keys ())

def extract_world66_europe_country (where):
  return extract_country (where)

world66_europe_map_urlform = \
  'http://www.world66.com/myworld66/visitedEurope/countrymap?visited=%s'
world66_europe_map_size = (552, 400)
world66_europe_map = world66_map (
  world66_europe_map_urlform, world66_europe_map_size,
  extract_country, world66_europe_country_to_abbrev)

def map_url (wheres):
  if isinstance (wheres, str): wheres = [wheres]
  wheres = map (cleanup_where, wheres)
  countries = list (set (
    country_to_tld.get (extract_country (where)) for where in wheres))
  if len (countries) == 1:
    if countries[0] == 'us':
      return world66_us_map (wheres)
    elif countries[0] == 'ca':
      return world66_canada_map (wheres)
  for country in countries:
    if country not in world66_europe_countries:
      break
  else:
    return world66_europe_map (wheres)
  return world66_world_map (wheres)

def map_html (wheres):
  map, size, unknown = map_url (wheres)
  if map:
    map = HTML.IMG (src = map)
    if size is not None:
      map['width'], map['height'] = size
    map += HTML.BR () + HTML.Span (world66_byline, class_ = 'mapbyline')
  else:
    map = ''
  if unknown:
    if map: map += HTML.BR ()
    map += HTML.Span ('[No map for %s]' % '; '.join (unknown),
                      class_ = 'maperror')
  return map

def test ():
  print(map_url (['Canada', 'United States', 'Armenia']))
  print(map_url (['Ontario, Canada', ['Quebec', 'Canada']]))

if __name__ == '__main__': test ()
