from api.appliancemanager.appliancemgmt import ApplianceMgmt

class Restart(ApplianceMgmt):
    def __init__(self):
        super(Restart, self).__init__(["Maintenance", "Reboot / Shutdown"])
        self.el = self.be.el['vxoa_maintenance_restart_system']
