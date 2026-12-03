from api.appliancemanager.appliancemgmt import ApplianceMgmt

class MonTunnels(ApplianceMgmt):
    def __init__(self):
        super(MonTunnels, self).__init__(["Monitoring", "Tunnels"])
        self.el = self.be.el['vxoa_monitor_tunnels']
        self.tb(index=self.el['table tunnel'])
