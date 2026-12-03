from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import *
from api.common.gmsrestsession import *
from api.common.utils import *

class ConfLoopback(ApplianceMgmt):
    def __init__(self):
        super(ConfLoopback, self).__init__(["Configuration", "Loopback"])
        self.el = self.be.el['vxoa_conf_loopback']
        self.tb(index=self.el['table interface'])
        self.rest = RestURL.LOOPBACK

    def parseRest(self, rest_data):
        results = []
        for loop, datas in list(rest_data.items()):
            result = [loop]
            result.append('up' if datas['admin'] == True else 'down')
            result.append('up' if datas['admin'] == True else 'down')
            result.append('%s%s%s' % (datas['ipaddr'], '/', datas['nmask']))
            result.append('NONE' if datas['label'] == '' else self.getLanInterfaceLabels()[datas['label']])
            result.append('Default' if datas['zone'] == 0 else list(self.getZones()[str(datas['zone'])].values())[0])
            results.append(result)
        return results

    def addLoopbacks(self):
        loopbacks = {}
        for i in range(1, 3):
            loopback = {}
            loopback['admin'] = True
            loopback['ipaddr'] = '%s.%s.%s.%s' % (i, i, i, i)
            loopback['nmask'] = i
            loopbacks['lo%s' % i] = loopback
        appliancePost(self.rest, loopbacks)
        return list(loopbacks.keys())

    def getZones(self):
        return applianceGet(RestURL.ZONES)

    def getLanInterfaceLabels(self):
        return applianceGet(RestURL.INTERFACES_LABELS)['lan']

    def parseZones(self):
        rest_data = applianceGet(RestURL.ZONES)
        zones = {'0': 'Default'}
        for key in rest_data:
            zones[key] = rest_data[key]['name']
        return zones

    def addFirewallZoneByRest(self, count=2):
        n_zones = {}
        o_zones = list(self.parseZones().keys())
        zone_id = int(o_zones.index(max(o_zones))) + 1
        for i in range(count):
            n_zones[str(zone_id + i)] = {'name': genRandomChar("alphabet", 6)}
        postGmsRestSession(GmsRestURL.ZONES, n_zones)

    def delAllZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})