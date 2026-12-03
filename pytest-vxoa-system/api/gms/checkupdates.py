from .report import TabReport

class CheckUpdates(TabReport):
    def __init__(self):
        super(CheckUpdates, self).__init__()
        self.el = self.be.el['gms_check_the_updates']
