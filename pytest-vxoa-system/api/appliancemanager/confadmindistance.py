from api.appliancemanager.appliancemgmt import ApplianceMgmt

class ConfAdminDistance(ApplianceMgmt):
    def __init__(self):
        super(ConfAdminDistance, self).__init__(["Configuration", "Admin Distance"])
        self.el = self.be.el['vxoa_conf_admin_distance']
    
    def parseRest(self, rest):
        results = []
        results.append([[str(rest['ebgp'])],[str(rest['ospf'])],[str(rest['sub_shared'])],[str(rest['sub_shared_ospf'])],[str(rest['ibgp'])],[str(rest['sub_shared_bgp'])],[str(rest['local'])]])
        return results