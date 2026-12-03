import pytest
from api.common.gms_dependency import *
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.ScheduleTZ,
    pytest.mark.TestScheduleTZApplyAllTZ,
    pytest.mark.skip()
]
class TestScheduleTZApplyAllTZ(unittest.TestCase):
    """
    Verify the default view of schedule timezone dialog
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = ScheduledJobsTab()
        
    def test_scheduleTZApplyAllTZ(self):
        self.step.genStep('Select all the appliances in the tree menu.')
        tree = DynaTree()
        tree.select(tree.getParent(tree.getAppliances()[0]))
        
        self.step.genStep('Click menu to open the schedule window.')
        srs = ScheduleRS()
        self.menu = menu = Menu()
        menu.open(srs.menu_nav[0], srs.menu_nav[1])
        
        self.step.genStep('Schedule a reboot job that will be executed one year later.')
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        org_date = ipb_start.value
        new_date = org_date[:7] + str(int(org_date[7:9])+1) + org_date[9:] + '\ue007'
        ipb_start.set(new_date)
        self.rdm_s = rdm_s = genRandomChar(length=random.randint(6, 12))
        dscp = srs.be.inputbox(ui_name=srs.el['inputbox def_description'], section=dlg_sec)
        dscp.set(rdm_s)
        time.sleep(3)
        srs.be.button(ui_name=srs.el['button def_schedule_reboot'], section=dlg_sec).click(5)
        
        self.step.genStep('Open dailog of schedule timezone.')
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.skdtz = skdtz = ScheduleTZ()
        menu.open(skdtz.menu_nav[0], skdtz.menu_nav[1])
        
        self.step.genStep('Get all the timezone.')
        sel_tz = skdtz.be.select(ui_name=skdtz.el['select def_tz'])
        all_tzs = sel_tz.options
        
        self.step.genStep('Verify all the options are right.')
        exp_tzs = self.drive_data['tzs']
        assert_equal(exp_tzs, all_tzs)
        
        self.org_tz = sel_tz.value
        sel_tz.set('Asia/Shanghai')
        skdtz.be.button(ui_name=skdtz.el['button def_save']).click(1.5)
        tzs_short = {'Atlantic/Canary': 'WEST', 'Australia/Melbourne': 'AEST', 'Etc/GMT+9': 'GMT+9', 'Etc/GMT+8': 'GMT+8', 'America/Halifax': 'ADT', 'America/Buenos_Aires': 'ART', 'Antarctica/Mawson': 'MAWT', 'Etc/GMT+3': 'GMT+3', 'Etc/GMT+2': 'GMT+2', 'Etc/GMT+1': 'GMT+1', 'Etc/GMT+0': 'GMT', 'America/Nipigon': 'EDT', 'Etc/GMT+6': 'GMT+6', 'Etc/GMT+5': 'GMT+5', 'America/Miquelon': 'PMDT', 'Asia/Taipei': 'CST', 'Canada/Newfoundland': 'NDT', 'America/Santa_Isabel': 'PDT', 'Etc/Zulu': 'UTC', 'Pacific/Wallis': 'WFT', 'Antarctica/Davis': 'DAVT', 'Africa/Libreville': 'WAT', 'America/Coral_Harbour': 'EST', 'Africa/Freetown': 'GMT', 'Singapore': 'SGT', 'Africa/Bissau': 'GMT', 'Asia/Dhaka': 'BDT', 'America/St_Lucia': 'AST', 'Europe/Amsterdam': 'CEST', 'Europe/Tirane': 'CEST', 'Pacific/Saipan': 'ChST', 'Africa/Abidjan': 'GMT', 'Asia/Kolkata': 'IST', 'Asia/Kashgar': 'XJT', 'America/Atka': 'HADT', 'America/Phoenix': 'MST', 'America/El_Salvador': 'CST', 'GMT': 'GMT', 'Europe/Nicosia': 'EEST', 'Europe/Madrid': 'CEST', 'Africa/Juba': 'EAT', 'America/Atikokan': 'EST', 'Etc/GMT-10': 'GMT-10', 'America/Santiago': 'CLST', 'America/Argentina/Buenos_Aires': 'ART', 'Europe/Brussels': 'CEST', 'Etc/GMT-0': 'GMT', 'Etc/GMT+7': 'GMT+7', 'America/Mazatlan': 'MDT', 'America/Glace_Bay': 'ADT', 'Arctic/Longyearbyen': 'CEST', 'Europe/Guernsey': 'BST', 'America/Argentina/San_Luis': 'ART', 'GB': 'BST', 'Antarctica/Rothera': 'ROTT', 'Europe/Stockholm': 'CEST', 'Pacific/Fiji': 'FJT', 'Pacific/Apia': 'WSDT', 'Etc/GMT+4': 'GMT+4', 'Pacific/Pago_Pago': 'SST', 'America/Aruba': 'AST', 'Canada/Yukon': 'PDT', 'Indian/Cocos': 'CCT', 'America/Indianapolis': 'EDT', 'America/Regina': 'CST', 'Pacific/Truk': 'CHUT', 'Pacific/Chuuk': 'CHUT', 'Asia/Rangoon': 'MMT', 'Pacific/Funafuti': 'TVT', 'US/Mountain': 'MDT', 'Africa/Lubumbashi': 'CAT', 'America/Mexico_City': 'CDT', 'America/Ensenada': 'PDT', 'America/Puerto_Rico': 'AST', 'Indian/Mauritius': 'MUT', 'Africa/Maseru': 'SAST', 'Universal': 'UTC', 'Europe/Berlin': 'CEST', 'Europe/Zurich': 'CEST', 'Europe/Jersey': 'BST', 'America/Guatemala': 'CST', 'Africa/Casablanca': 'WET', 'Africa/Sao_Tome': 'GMT', 'Pacific/Port_Moresby': 'PGT', 'Asia/Kuching': 'MYT', 'Africa/Bujumbura': 'CAT', 'Europe/Chisinau': 'EEST', 'W-SU': 'MSK', 'America/Montevideo': 'UYT', 'Asia/Krasnoyarsk': 'KRAT', 'Australia/Canberra': 'AEST', 'Atlantic/Bermuda': 'ADT', 'Asia/Ujung_Pandang': 'WITA', 'America/Araguaina': 'BRT', 'Asia/Tehran': 'IRST', 'Asia/Saigon': 'ICT', 'Asia/Baku': 'AZST', 'America/Thule': 'ADT', 'America/Louisville': 'EDT', 'America/Moncton': 'ADT', 'America/St_Barthelemy': 'AST', 'Europe/Helsinki': 'EEST', 'Europe/Oslo': 'CEST', 'Atlantic/Cape_Verde': 'CVT', 'America/Tegucigalpa': 'CST', 'America/Porto_Acre': 'ACT', 'America/Santarem': 'BRT', 'Navajo': 'MDT', 'America/Boise': 'MDT', 'America/Guadeloupe': 'AST', 'Europe/Copenhagen': 'CEST', 'America/Nassau': 'EDT', 'America/Indiana/Marengo': 'EDT', 'Europe/Prague': 'CEST', 'America/Argentina/Cordoba': 'ART', 'Libya': 'EET', 'Europe/Samara': 'SAMT', 'Asia/Hovd': 'HOVT', 'America/Danmarkshavn': 'GMT', 'America/Scoresbysund': 'EGST', 'America/Eirunepe': 'ACT', 'Canada/Pacific': 'PDT', 'Asia/Baghdad': 'AST', 'Africa/Monrovia': 'GMT', 'America/Manaus': 'AMT', 'America/Godthab': 'WGST', 'Etc/UCT': 'UCT', 'GB-Eire': 'BST', 'Canada/Saskatchewan': 'CST', 'Etc/Greenwich': 'GMT', 'America/Catamarca': 'ART', 'America/North_Dakota/Beulah': 'CDT', 'America/Chihuahua': 'MDT', 'America/Iqaluit': 'EDT', 'America/St_Vincent': 'AST', 'Portugal': 'WEST', 'Europe/Tiraspol': 'EEST', 'America/Vancouver': 'PDT', 'Asia/Ho_Chi_Minh': 'ICT', 'Europe/Busingen': 'CEST', 'America/Panama': 'EST', 'Europe/Volgograd': 'MSK', 'Africa/Bamako': 'GMT', 'Etc/GMT0': 'GMT', 'Europe/Uzhgorod': 'EEST', 'Africa/Banjul': 'GMT', 'Asia/Aqtau': 'AQTT', 'Etc/GMT+12': 'GMT+12', 'Asia/Thimphu': 'BTT', 'Africa/Timbuktu': 'GMT', 'Africa/Accra': 'GMT', 'America/Belize': 'CST', 'America/Edmonton': 'MDT', 'Africa/Malabo': 'WAT', 'Europe/Minsk': 'MSK', 'Greenwich': 'GMT', 'Asia/Tashkent': 'UZT', 'Asia/Tokyo': 'JST', 'PST8PDT': 'PDT', 'Pacific/Kiritimati': 'LINT', 'Australia/Sydney': 'AEST', 'America/Argentina/ComodRivadavia': 'ART', 'Europe/Riga': 'EEST', 'Atlantic/Madeira': 'WEST', 'Asia/Dili': 'TLT', 'Africa/Mbabane': 'SAST', 'Asia/Oral': 'ORAT', 'Asia/Aden': 'AST', 'Europe/Isle_of_Man': 'BST', 'Europe/Istanbul': 'EEST', 'Asia/Magadan': 'MAGT', 'Africa/Kinshasa': 'WAT', 'Europe/Zaporozhye': 'EEST', 'Europe/Malta': 'CEST', 'Turkey': 'EEST', 'Asia/Anadyr': 'ANAT', 'Australia/Lindeman': 'AEST', 'US/Samoa': 'SST', 'America/Argentina/Ushuaia': 'ART', 'Asia/Chungking': 'CST', 'Pacific/Galapagos': 'GALT', 'Pacific/Niue': 'NUT', 'America/Bogota': 'COT', 'US/Pacific': 'PDT', 'America/Dawson': 'PDT', 'Atlantic/Jan_Mayen': 'CEST', 'America/Recife': 'BRT', 'America/Chicago': 'CDT', 'Asia/Choibalsan': 'CHOT', 'MST': 'MST', 'Pacific/Kwajalein': 'MHT', 'Asia/Yerevan': 'AMT', 'America/La_Paz': 'BOT', 'Australia/Broken_Hill': 'ACST', 'Poland': 'CEST', 'Africa/Cairo': 'EEST', 'America/Cuiaba': 'AMT', 'Africa/Lusaka': 'CAT', 'America/Grenada': 'AST', 'Pacific/Guadalcanal': 'SBT', 'America/St_Johns': 'NDT', 'Indian/Christmas': 'CXT', 'America/Yellowknife': 'MDT', 'America/Jujuy': 'ART', 'America/Argentina/Rio_Gallegos': 'ART', 'Australia/LHI': 'LHDT', 'Asia/Vientiane': 'ICT', 'Asia/Kuwait': 'AST', 'Europe/Lisbon': 'WEST', 'Africa/Conakry': 'GMT', 'America/Matamoros': 'CDT', 'Asia/Dubai': 'GST', 'America/Argentina/Tucuman': 'ART', 'Pacific/Gambier': 'GAMT', 'Asia/Hebron': 'EET', 'Asia/Chongqing': 'CST', 'Australia/NSW': 'AEST', 'Antarctica/Vostok': 'VOST', 'America/Caracas': 'VET', 'America/Noronha': 'FNT', 'Europe/Podgorica': 'CEST', 'Africa/Algiers': 'CET', 'Africa/Harare': 'CAT', 'Africa/Ndjamena': 'WAT', 'America/Hermosillo': 'MST', 'Pacific/Palau': 'PWT', 'America/Guayaquil': 'ECT', 'Asia/Kuala_Lumpur': 'MYT', 'Atlantic/Faeroe': 'WEST', 'America/Menominee': 'CDT', 'America/Costa_Rica': 'CST', 'Asia/Kamchatka': 'PETT', 'Europe/Ljubljana': 'CEST', 'Asia/Vladivostok': 'VLAT', 'Indian/Mayotte': 'EAT', 'Asia/Phnom_Penh': 'ICT', 'Africa/Tunis': 'CET', 'America/Managua': 'CST', 'Asia/Qatar': 'AST', 'Asia/Ulan_Bator': 'ULAT', 'Asia/Brunei': 'BNT', 'Israel': 'IDT', 'America/Tortola': 'AST', 'NZ-CHAT': 'CHADT', 'Asia/Dushanbe': 'TJT', 'Asia/Katmandu': 'NPT', 'America/Argentina/Salta': 'ART', 'America/Tijuana': 'PDT', 'Europe/Luxembourg': 'CEST', 'Pacific/Fakaofo': 'TKT', 'America/Martinique': 'AST', 'America/Antigua': 'AST', 'America/Indiana/Indianapolis': 'EDT', 'America/Argentina/La_Rioja': 'ART', 'Pacific/Tahiti': 'TAHT', 'Asia/Novokuznetsk': 'KRAT', 'UTC': 'UTC', 'Asia/Omsk': 'OMST', 'America/Pangnirtung': 'EDT', 'Antarctica/Macquarie': 'MIST', 'Europe/Zagreb': 'CEST', 'Europe/Belfast': 'BST', 'Etc/GMT-12': 'GMT-12', 'Etc/GMT-14': 'GMT-14', 'Pacific/Marquesas': 'MART', 'US/Central': 'CDT', 'America/Asuncion': 'PYT', 'Europe/Vienna': 'CEST', 'America/New_York': 'EDT', 'Pacific/Norfolk': 'NFT', 'Mexico/General': 'CDT', 'Africa/Bangui': 'WAT', 'CST6CDT': 'CDT', 'Etc/GMT': 'GMT', 'Australia/Hobart': 'AEST', 'America/Juneau': 'AKDT', 'Pacific/Rarotonga': 'CKT', 'America/Inuvik': 'MDT', 'America/Ojinaga': 'MDT', 'Asia/Yakutsk': 'YAKT', 'Antarctica/McMurdo': 'NZDT', 'America/Montreal': 'EDT', 'America/Kentucky/Louisville': 'EDT', 'America/Toronto': 'EDT', 'Asia/Jayapura': 'WIT', 'America/Bahia': 'BRT', 'Asia/Seoul': 'KST', 'Africa/Ouagadougou': 'GMT', 'Brazil/Acre': 'ACT', 'Indian/Comoro': 'EAT', 'Asia/Muscat': 'GST', 'America/Virgin': 'AST', 'Africa/Porto-Novo': 'WAT', 'Europe/Paris': 'CEST', 'America/Port_of_Spain': 'AST', 'Pacific/Wake': 'WAKT', 'Hongkong': 'HKT', 'WET': 'WEST', 'Europe/Kaliningrad': 'EET', 'Europe/Tallinn': 'EEST', 'Indian/Mahe': 'SCT', 'Asia/Calcutta': 'IST', 'America/Indiana/Tell_City': 'CDT', 'Australia/South': 'ACST', 'Australia/Darwin': 'ACST', 'America/Argentina/Jujuy': 'ART', 'America/Whitehorse': 'PDT', 'Pacific/Pitcairn': 'PST', 'America/Swift_Current': 'CST', 'America/Creston': 'MST', 'America/Adak': 'HADT', 'Asia/Singapore': 'SGT', 'America/Montserrat': 'AST', 'America/Mendoza': 'ART', 'PRC': 'CST', 'Africa/Nairobi': 'EAT', 'Europe/Simferopol': 'MSK', 'Asia/Thimbu': 'BTT', 'America/Maceio': 'BRT', 'Pacific/Easter': 'EASST', 'America/Detroit': 'EDT', 'America/Shiprock': 'MDT', 'Asia/Urumqi': 'XJT', 'Europe/Moscow': 'MSK', 'America/Indiana/Vincennes': 'EDT', 'America/Indiana/Petersburg': 'EDT', 'Africa/Asmara': 'EAT', 'Brazil/DeNoronha': 'FNT', 'Asia/Kathmandu': 'NPT', 'Asia/Pontianak': 'WIB', 'Jamaica': 'EST', 'Canada/Central': 'CDT', 'Asia/Ulaanbaatar': 'ULAT', 'America/Rainy_River': 'CDT', 'Africa/Dar_es_Salaam': 'EAT', 'Africa/Kampala': 'EAT', 'Asia/Colombo': 'IST', 'America/Port-au-Prince': 'EDT', 'Canada/Mountain': 'MDT', 'America/Cayman': 'EST', 'Australia/Adelaide': 'ACST', 'Etc/Universal': 'UTC', 'Europe/Athens': 'EEST', 'America/Curacao': 'AST', 'America/Cambridge_Bay': 'MDT', 'Africa/Luanda': 'WAT', 'Indian/Kerguelen': 'TFT', 'Africa/Khartoum': 'EAT', 'Pacific/Chatham': 'CHADT', 'America/Indiana/Winamac': 'EDT', 'Asia/Manila': 'PHT', 'America/Santo_Domingo': 'AST', 'Asia/Dacca': 'BDT', 'America/Cordoba': 'ART', 'Asia/Tbilisi': 'GET', 'Europe/Gibraltar': 'CEST', 'Asia/Karachi': 'PKT', 'EET': 'EEST', 'Asia/Harbin': 'CST', 'Australia/Lord_Howe': 'LHST', 'Pacific/Yap': 'CHUT', 'Etc/GMT-9': 'GMT-9', 'Etc/GMT-8': 'GMT-8', 'America/Bahia_Banderas': 'CDT', 'America/Kralendijk': 'AST', 'Etc/GMT-1': 'GMT-1', 'Australia/Tasmania': 'AEST', 'Etc/GMT-3': 'GMT-3', 'Etc/GMT-2': 'GMT-2', 'Etc/GMT-5': 'GMT-5', 'Etc/GMT-4': 'GMT-4', 'Etc/GMT-7': 'GMT-7', 'Etc/GMT-6': 'GMT-6', 'America/Boa_Vista': 'AMT', 'Eire': 'IST', 'Europe/Andorra': 'CEST', 'ROK': 'KST', 'America/St_Kitts': 'AST', 'Cuba': 'CDT', 'Africa/Tripoli': 'EET', 'Pacific/Honolulu': 'HST', 'America/Paramaribo': 'SRT', 'Indian/Reunion': 'RET', 'Atlantic/Stanley': 'FKST', 'America/St_Thomas': 'AST', 'Etc/GMT-11': 'GMT-11', 'Pacific/Majuro': 'MHT', 'CET': 'CEST', 'Pacific/Tongatapu': 'TOT', 'America/Dawson_Creek': 'MST', 'Asia/Hong_Kong': 'HKT', 'Asia/Macau': 'CST', 'MST7MDT': 'MDT', 'Europe/Belgrade': 'CEST', 'Etc/GMT-13': 'GMT-13', 'Pacific/Enderbury': 'PHOT', 'America/Blanc-Sablon': 'AST', 'Australia/West': 'AWST', 'Brazil/West': 'AMT', 'Antarctica/Syowa': 'SYOT', 'Europe/Mariehamn': 'EEST', 'America/Jamaica': 'EST', 'Europe/Kiev': 'EEST', 'America/Thunder_Bay': 'EDT', 'Africa/El_Aaiun': 'WEST', 'Europe/Budapest': 'CEST', 'Canada/Eastern': 'EDT', 'America/Los_Angeles': 'PDT', 'Pacific/Midway': 'SST', 'America/Goose_Bay': 'ADT', 'Iran': 'IRST', 'Asia/Amman': 'EEST', 'Asia/Kabul': 'AFT', 'Asia/Sakhalin': 'SAKT', 'Indian/Antananarivo': 'EAT', 'Africa/Windhoek': 'WAST', 'Europe/Bucharest': 'EEST', 'Europe/Bratislava': 'CEST', 'Asia/Makassar': 'WITA', 'America/Sitka': 'AKDT', 'Atlantic/Reykjavik': 'GMT', 'Asia/Nicosia': 'EEST', 'Etc/GMT+11': 'GMT+11', 'Etc/GMT+10': 'GMT+10', 'Pacific/Ponape': 'PONT', 'Japan': 'JST', 'America/Guyana': 'GYT', 'Pacific/Pohnpei': 'PONT', 'America/Sao_Paulo': 'BRT', 'Kwajalein': 'MHT', 'Australia/Yancowinna': 'ACST', 'America/Marigot': 'AST', 'America/Lower_Princes': 'AST', 'Australia/Perth': 'AWST', 'America/Merida': 'CDT', 'Africa/Djibouti': 'EAT', 'Asia/Jakarta': 'WIB', 'Antarctica/Palmer': 'CLST', 'EST5EDT': 'EDT', 'US/East-Indiana': 'EDT', 'America/Porto_Velho': 'AMT', 'Africa/Johannesburg': 'SAST', 'Atlantic/South_Georgia': 'GST', 'Canada/East-Saskatchewan': 'CST', 'US/Pacific-New': 'PDT', 'Chile/Continental': 'CLST', 'Pacific/Noumea': 'NCT', 'Asia/Tel_Aviv': 'IDT', 'Antarctica/Troll': 'CEST', 'America/Campo_Grande': 'AMT', 'Asia/Istanbul': 'EEST', 'America/Rosario': 'ART', 'Asia/Bangkok': 'ICT', 'Asia/Irkutsk': 'IRKT', 'Europe/Sarajevo': 'CEST', 'Australia/Victoria': 'AEDT', 'US/Aleutian': 'HADT', 'Australia/ACT': 'AEST', 'Africa/Niamey': 'WAT', 'Asia/Pyongyang': 'KST', 'Australia/North': 'ACST', 'America/Belem': 'BRT', 'NZ': 'NZDT', 'Africa/Nouakchott': 'GMT', 'Africa/Douala': 'WAT', 'Asia/Bishkek': 'KGT', 'Africa/Ceuta': 'CEST', 'Asia/Ashkhabad': 'TMT', 'Europe/Rome': 'CEST', 'America/Winnipeg': 'CDT', 'America/Knox_IN': 'CDT', 'Atlantic/Faroe': 'WEST', 'Asia/Aqtobe': 'AQTT', 'Europe/Monaco': 'CEST', 'Europe/Vilnius': 'EEST', 'America/Cayenne': 'GFT', 'Africa/Dakar': 'GMT', 'Africa/Blantyre': 'CAT', 'America/Fortaleza': 'BRT', 'Europe/Sofia': 'EEST', 'Africa/Mogadishu': 'EAT', 'US/Eastern': 'EDT', 'Pacific/Samoa': 'SST', 'America/Kentucky/Monticello': 'EDT', 'Pacific/Tarawa': 'GILT', 'US/Michigan': 'EDT', 'America/Rio_Branco': 'ACT', 'Africa/Addis_Ababa': 'EAT', 'America/Cancun': 'CDT', 'Pacific/Efate': 'VUT', 'Pacific/Johnston': 'HST', 'America/Dominica': 'AST', 'America/Havana': 'CDT', 'America/Argentina/San_Juan': 'ART', 'Australia/Brisbane': 'AEST', 'Chile/EasterIsland': 'EASST', 'Pacific/Guam': 'ChST', 'Pacific/Kosrae': 'KOST', 'Canada/Atlantic': 'ADT', 'US/Arizona': 'MST', 'Asia/Qyzylorda': 'QYZT', 'Europe/San_Marino': 'CEST', 'Atlantic/Azores': 'AZOST', 'Asia/Jerusalem': 'IDT', 'America/Barbados': 'AST', 'America/North_Dakota/New_Salem': 'CDT', 'Australia/Eucla': 'ACWST', 'Asia/Shanghai': 'CST', 'US/Alaska': 'AKDT', 'America/Rankin_Inlet': 'CDT', 'Asia/Beirut': 'EEST', 'Africa/Maputo': 'CAT', 'America/Metlakatla': 'PST', 'Asia/Samarkand': 'UZT', 'Asia/Bahrain': 'AST', 'Asia/Ashgabat': 'TMT', 'GMT0': 'GMT', 'America/Denver': 'MDT', 'Indian/Chagos': 'IOT', 'Asia/Riyadh': 'AST', 'America/Lima': 'PET', 'Africa/Gaborone': 'CAT', 'Europe/London': 'BST', 'Europe/Warsaw': 'CEST', 'Asia/Ust-Nera': 'VLAT', 'Europe/Vaduz': 'CEST', 'America/Anguilla': 'AST', 'Asia/Damascus': 'EEST', 'America/North_Dakota/Center': 'CDT', 'America/Resolute': 'CDT', 'UCT': 'UCT', 'America/Indiana/Vevay': 'EDT', 'Atlantic/St_Helena': 'GMT', 'Iceland': 'GMT', 'Asia/Gaza': 'EET', 'Indian/Maldives': 'MVT', 'Europe/Vatican': 'CEST', 'Antarctica/DumontDUrville': 'DDUT', 'America/Argentina/Catamarca': 'ART', 'America/Indiana/Knox': 'CDT', 'Asia/Almaty': 'ALMT', 'Australia/Queensland': 'AEST', 'HST': 'HST', 'Africa/Lome': 'GMT', 'Asia/Macao': 'CST', 'Asia/Novosibirsk': 'NOVT', 'EST': 'EST', 'Mexico/BajaNorte': 'PDT', 'Africa/Kigali': 'CAT', 'Asia/Yekaterinburg': 'YEKT', 'Africa/Brazzaville': 'WAT', 'America/Grand_Turk': 'AST', 'Mexico/BajaSur': 'MDT', 'America/Fort_Wayne': 'EDT', 'America/Nome': 'AKDT', 'Europe/Dublin': 'IST', 'America/Yakutat': 'AKDT', 'Africa/Lagos': 'WAT', 'US/Hawaii': 'HST', 'Pacific/Auckland': 'NZDT', 'America/Argentina/Mendoza': 'ART', 'Zulu': 'UTC', 'US/Indiana-Starke': 'CDT', 'Egypt': 'EET', 'Australia/Currie': 'AEST', 'Etc/UTC': 'UTC', 'Brazil/East': 'BRT', 'Antarctica/Casey': 'AWST', 'Antarctica/South_Pole': 'NZDT', 'Asia/Khandyga': 'YAKT', 'America/Anchorage': 'AKDT', 'Europe/Skopje': 'CEST', 'America/Monterrey': 'CDT', 'Africa/Asmera': 'EAT', 'Pacific/Nauru': 'NRT', 'MET': 'MEST'}
        exp_tzs.remove('Asia/Chita')
        exp_tzs.remove('Asia/Srednekolymsk')
        exp_tzs.remove('GMT+0')
        exp_tzs.remove('GMT-0')
        exp_tzs.remove('Pacific/Bougainville')
        exp_tzs.remove('ROC')
        cnt = len(exp_tzs)
        i = 0
        while i < 10 :
            tz = exp_tzs[random.randint(0, cnt-1)]
            self.step.genStep('Set schedule timezone as "%s" and save.'  % tz)
            menu.open(skdtz.menu_nav[0], skdtz.menu_nav[1])
            sel_tz = skdtz.be.select(ui_name=skdtz.el['select def_tz'], ignore_hidden=True)
            sel_tz.click(1)
            sel_tz.set(tz)
            skdtz.be.button(ui_name=skdtz.el['button def_save']).click(0.5)
            self.step.genStep('Verify successful message for the save is displayed.')
            msg = skdtz.el['text save_msg'] % tz
            assert_true(skdtz.be.text(ui_name=msg).is_displayed())
            self.step.genStep('Verify schedule time and next run time are all changed.')
            time.sleep(5)
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click(0.5)
            self.report.waitProgressBarInvisiable()
            time.sleep(1)
            tb_data = self.report.tb.data([self.report.el['table description'], self.report.el['table schedule'], self.report.el['table next_run']], True)
            skd_tz = re.compile(".* \d+:\d+ (.*)").match(tb_data[0][1]).group(1)
            next_tz = re.compile(".* \d+:\d+ (.*)").match(tb_data[0][2]).group(1)
            assert_equal(skd_tz, tzs_short[tz])
            assert_equal(next_tz, tzs_short[tz])
            i += 1
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the job of reboot appliance.')
            Sel().refresh()
            self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
            self.report.delJobs(self.rdm_s)
            self.step.genStep('Restore schedule timezone.')
            self.menu.open(self.skdtz.menu_nav[0], self.skdtz.menu_nav[1])
            self.skdtz.be.select(ui_name=self.skdtz.el['select def_tz']).set(self.org_tz)
            self.skdtz.be.button(ui_name=self.skdtz.el['button def_save']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
