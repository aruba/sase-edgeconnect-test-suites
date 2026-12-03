from api.appliancemanager.appliancemgmt import ApplianceMgmt

class MonSaasopt(ApplianceMgmt):
    def __init__(self):
        super(MonSaasopt, self).__init__(["Monitoring", "SaaS Optimization"])
        self.el = self.be.el['vxoa_monitor_saasoptimization']
