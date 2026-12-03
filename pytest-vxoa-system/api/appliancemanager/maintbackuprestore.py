from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.sel import Sel
import time

class BackupRestore(ApplianceMgmt):
    def __init__(self):
        super(BackupRestore, self).__init__(["Maintenance", "Backup/Restore"])
        time.sleep(3)
        self.el = self.be.el['vxoa_maintenance_backuprestore']
        self.tb(index=self.el['table hdr_filename'])
    
    def switchToHome(self):
        self.menu.select()
        time.sleep(6)
    
    def clearNoneActiveCfgFile(self):
        """
        Clear .
        """
        all_cfg = self.tb.data()
        all_cfg.reverse()
        for cfg in all_cfg:
            if cfg[1] == 'false':
                self.tb.delete(row=cfg[0])
                self.be.button(ui_name=self.el['button confirm_delete']).click(0.5)
        
