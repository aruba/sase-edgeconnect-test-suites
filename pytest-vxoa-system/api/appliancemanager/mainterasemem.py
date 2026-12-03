from api.appliancemanager.appliancemgmt import ApplianceMgmt

class EraseNetworkMem(ApplianceMgmt):
    def __init__(self):
        super(EraseNetworkMem, self).__init__(["Maintenance", "Erase Network Memory"])
        self.el = self.be.el['vxoa_maintenance_erasenetworkmem']
