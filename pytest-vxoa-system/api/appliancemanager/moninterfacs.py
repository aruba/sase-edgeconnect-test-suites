from api.appliancemanager.appliancemgmt import ApplianceMgmt

class MonInterfaces(ApplianceMgmt):
    def __init__(self):
        super(MonInterfaces, self).__init__(["Monitoring", "Interfaces"])
        self.el = self.be.el['vxoa_monitor_interfaces']
