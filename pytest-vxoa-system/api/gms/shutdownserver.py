from .report import TabReport

class ShutdownServer(TabReport):
    def __init__(self):
        super(ShutdownServer, self).__init__()
        self.el = self.be.el['gms_shutdown_server']
