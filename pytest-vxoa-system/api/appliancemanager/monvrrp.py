from api.appliancemanager.appliancemgmt import ApplianceMgmt

class MonVRRP(ApplianceMgmt):
    def __init__(self):
        super(MonVRRP, self).__init__(["Monitoring", "VRRP"])
        self.el = self.be.el['vxoa_monitor_vrrp']
        self.tb(index=self.el['table group_id'])
    
    def parseRest(self, rest):
        results = []
        for entry in rest:
            results.append([str(entry['groupId']),entry['interface'],entry['mode'],entry['enable'],entry['vipaddr'],str(entry['adv_timer']),str(entry['priority']),entry['preempt'],entry['masterip'],entry['vmac'],str(entry['master_transitions']),entry['vipowner']])
        return results
