from api.appliancemanager.appliancemgmt import ApplianceMgmt

class MonNetflow(ApplianceMgmt):
    def __init__(self):
        super(MonNetflow, self).__init__(["Monitoring", "Flow Export"])
        self.el = self.be.el['vxoa_monitor_netflow']
