from .report import TabReport

class InterfaceLabels(TabReport):
    def __init__(self):
        super(InterfaceLabels, self).__init__()
        self.el = self.be.el['gms_interface_labels']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_interface_labels']]
        self.lb_tb = self.tb(table=self.el['text title'])
        self.lb_tb(index=self.el['table label'])

    def parseRest(self, rest_data):
        results = []
        for data in list(rest_data['wan'].values()):
             if data['active'] == True:
                 results.append(['wan', data['name']])
        for data in list(rest_data['lan'].values()):
             if data['active'] == True:
                 results.append(['lan', data['name']])
        return results
