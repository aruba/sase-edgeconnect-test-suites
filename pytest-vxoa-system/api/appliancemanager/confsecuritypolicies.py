from api.appliancemanager.policy import Policy
from api.common.appliancerestsession import RestURL, applianceGet, appliancePost
from api.common.gmsrestsession import *
from api.common.utils import *

class ConfSecurityPolicies(Policy):
    def __init__(self):
        super(ConfSecurityPolicies, self).__init__(["Configuration", "Security Policies"])
        self.el = self.be.el['vxoa_security_policies']
        self.tb(index=self.el['table def_priority'])
        self.rest = RestURL.SECURITY_MAPS

    def parseZones(self):
        rest_data = applianceGet(RestURL.ZONES)
        zones = {'0': 'Default'}
        for key in rest_data:
            zones[key] = rest_data[key]['name']
        return zones

    def delAllZones(self):
        appliancePost(RestURL.ZONES, {})

    def addFirewallZoneByRest(self, count=2):
        n_zones = {}
        o_zones = list(self.parseZones().keys())
        zone_id = int(o_zones.index(max(o_zones))) + 1
        for i in range(count):
            n_zones[str(zone_id + i)] = {'name': genRandomChar("alphabet", 6)}
        postGmsRestSession(GmsRestURL.ZONES, n_zones)

    def parseRest(self, rest_data, default_view=True):
        results = []
        zone_name = self.parseZones()
        if isinstance(rest_data, dict):
            for map_name in list(rest_data.keys()):
                if isinstance(rest_data[map_name], dict):
                    zone_id = rest_data[map_name]['self'].split('_')
                    for rule in list(rest_data[map_name]['prio'].values()):
                        result = []
                        if default_view == True:
                            result.append(zone_name[zone_id[0]])
                            result.append(zone_name[zone_id[1]])
                        result.append(str(rule['self']))
                        result.append(self.parseMatchCriteria(rule['match']))
                        result.append(rule['set']['action'])
                        result.append(True if rule['misc']['rule'] == 'enable' else False)
                        result.append(self.parseLogging(rule['misc']))
                        result.append(rule['misc']['tag']) if 'tag' in rule['misc'] else result.append('')
                        result.append(rule['comment'])
                        result.append('')
                        results.append(result)
        return results

    def parseLogging(self, misc):
        if misc['logging'] == 'disable':
            return 'None'
        else:
            logging_pri = misc['logging_priority']
            if logging_pri == '1':
                return 'Emergency'
            elif logging_pri == '2':
                return 'Alert'
            elif logging_pri == '3':
                return 'Critical'
            elif logging_pri == '4':
                return 'Error'
            elif logging_pri == '5':
                return 'Warning'
            elif logging_pri == '6':
                return 'Notice'
            elif logging_pri == '7':
                return 'Info'
            elif logging_pri == '8':
                return 'Debug'