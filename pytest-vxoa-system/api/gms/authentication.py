from .report import TabReport

class Authentication(TabReport):
    def __init__(self):
        super(Authentication, self).__init__()
        self.el = self.be.el['gms_authentication']
