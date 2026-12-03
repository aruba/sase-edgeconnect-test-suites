from api.appliancemanager.appliancemgmt import ApplianceMgmt

class AdminUMBanners(ApplianceMgmt):
    def __init__(self):
        super(AdminUMBanners, self).__init__(["Administration", "Banners"])
        self.ens = self.be.el['vxoa_admin_user-management']

