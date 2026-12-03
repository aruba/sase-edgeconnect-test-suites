from api.appliancemanager.appliancemgmt import ApplianceMgmt

class WCCP(ApplianceMgmt):
    def __init__(self):
        super(WCCP, self).__init__(["Configuration", "WCCP"])
        self.el = self.be.el['vxoa_conf_wccp']
        self.tb(index=self.el['table gid'])
        
