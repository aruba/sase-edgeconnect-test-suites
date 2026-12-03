from .report import TabReport

class ConfHistory(TabReport):
    """
    Class for configuration history.
    """
    def __init__(self):
        super(ConfHistory, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_cfg_history']]
        self.el = self.be.el['gms_conf_history']
        self.tb = self.tb(table=self.el['text title'])
        
        
    def delCfg(self, row=None, quantity=None, interval=1):
        """
        delete the specified row.
        row: Both int and string are accepted. If row=None, it means delete all rows in the table.
        """
        total_entry = len(self.tb.data())
        if total_entry == 0:
            return
        else:    
            if row == None:
                for i in range(total_entry):
                    self.tb.delete(1, quantity, interval)
                    self.be.button(ui_name=self.el['button del']).click(1)
            else:
                self.tb.delete(row, quantity, interval)
                self.be.button(ui_name=self.el['button del']).click(1)
                    
