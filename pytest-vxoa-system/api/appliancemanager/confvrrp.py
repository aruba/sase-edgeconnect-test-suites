from api.appliancemanager.appliancemgmt import ApplianceMgmt

class VRRP(ApplianceMgmt):
    def __init__(self):
        super(VRRP, self).__init__(["Configuration", "VRRP"])
        self.el = self.be.el['vxoa_conf_vrrp']
        self.tb(index=self.el['table group_id'])
    
    def parseRest(self, rest):
        results = []
        for entry in rest:
            results.append([str(entry['groupId']),entry['interface'],entry['enable'],entry['vipaddr'],str(entry['adv_timer']),str(entry['priority']),entry['preempt'],entry['desc']])
        return results
