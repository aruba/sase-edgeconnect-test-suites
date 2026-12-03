from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL

class NextHop(ApplianceMgmt):
    def __init__(self):
        super(NextHop, self).__init__(["Monitoring", "Route Next Hops"])
        self.el = self.be.el['vxoa_monitor_nexthop']
        self.rest = RestURL.NEXTHOP
    
    def parseRest(self, rest_data):
        results = []
        for entry in rest_data:
            results.append([entry['nhop_ip'],entry['nhop_ifname'],entry['source'],entry['nhop_state'].capitalize()])
        return results
