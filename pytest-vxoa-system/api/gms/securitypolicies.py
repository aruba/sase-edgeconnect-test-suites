from .report import TabReport
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL
from api.common.utils import *

class SecurityPolicies(TabReport):
    """
    Load security policies tab from UI
    """
    def __init__(self):
        super(SecurityPolicies, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_security_policies']]
        self.el = self.be.el['gms_security_policies']
        self.tb(table=self.el['text title'])
        self.rest = RestURL.SECURITY_MAPS

    def addFirewallZoneByRest(self, count=2):
        n_zones = {}
        o_zones = list(self.parseZones().keys())
        zone_id = int(o_zones.index(max(o_zones))) + 1
        for i in range(count):
            n_zones[str(zone_id + i)] = {'name': genRandomChar("alphabet", 6)}
        postGmsRestSession(GmsRestURL.ZONES, n_zones)

    def parseZones(self):
        rest_data = getGmsRestSession(GmsRestURL.ZONES)
        zones = {'0': 'Default'}
        for key in rest_data:
            zones[key] = rest_data[key]['name']
        return zones

    def parseRest(self, rest_data):
        results = []
        zone_name = self.parseZones()
        for map_name in list(rest_data.keys()):
            if isinstance(rest_data[map_name], dict):
                zone_id = list(rest_data[map_name].values())[1]['self'].split('_')
                for rule in list(rest_data[map_name].values())[1]['prio'].values():
                    result = []
                    result.append(zone_name[zone_id[0]])
                    result.append(zone_name[zone_id[1]])
                    result.append(str(rule['self']))
                    result.append(self.parseMatchCriteria(rule['match']))
                    result.append(rule['set']['action'])
                    result.append('Yes' if rule['misc']['rule'] == 'enable' else 'No')
                    result.append(rule['misc']['tag']) if 'tag' in rule['misc'] else result.append('')
                    result.append(rule['comment'])
                    results.append(result)
            else:
                results.append(['No data available', '', '0', 'Match Everything', '', 'No', '', ''])
        return results

