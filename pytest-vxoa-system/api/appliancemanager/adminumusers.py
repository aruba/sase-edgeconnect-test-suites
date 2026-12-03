from api.appliancemanager.appliancemgmt import ApplianceMgmt

class AdminUMUsers(ApplianceMgmt):
    def __init__(self):
        super(AdminUMUsers, self).__init__(["Administration", "Users"])
        self.el = self.be.el['vxoa_admin_users']
        self.ua_tb = self.tb(table=self.el['text user_accounts'],index=self.el['table ua_user_name'])

