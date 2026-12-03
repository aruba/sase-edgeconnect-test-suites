from .report import TabReport

class UserManagement(TabReport):
    def __init__(self):
        super(UserManagement, self).__init__()
        self.el = self.be.el['gms_user_management']
        self.tb = self.tb(table=self.el['text title'])
        self.tb(index=self.el['table username'])

