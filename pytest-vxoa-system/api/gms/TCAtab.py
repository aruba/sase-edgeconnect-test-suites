from .report import TabReport
from api.common.appliancerestsession import RestURL

class TCATab(TabReport):
    """
    Load 'Threshold Crossing Alert' tab from UI
    """
    def __init__(self):
        super(TCATab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_sta_tca']]
        self.el = self.be.el['gms_tca_tab']
        self.tb(index=self.el['table name'])
        self.rest = RestURL.TCA_SYSTEM
    
    def parseRest(self, rest_data):
        results = []
        for tca in list(rest_data.keys()):
            temp = []
            temp.append(rest_data[tca]['UI']['descr'])
            unit = rest_data[tca]['UI']['units']
            unit = " %s" % unit if unit != 'tenth %' and unit != '%' else unit
            temp.append("%s%s" % (int(rest_data[tca]['dft']['rising']['raiseVal'])/10, '%') if unit == 'tenth %' else "%s%s" % (rest_data[tca]['dft']['rising']['raiseVal'],unit))
            temp.append("%s%s" % (int(rest_data[tca]['dft']['rising']['clearVal'])/10, '%') if unit == 'tenth %' else "%s%s" % (rest_data[tca]['dft']['rising']['clearVal'],unit))
            temp.append(str(int(rest_data[tca]['dft']['rising']['sustain'])+1))
            temp.append('Yes' if rest_data[tca]['dft']['rising']['is_set'] else 'No')
            temp.append("%s%s" % (int(rest_data[tca]['dft']['falling']['raiseVal'])/10, '%') if unit == 'tenth %' else "%s%s" % (rest_data[tca]['dft']['falling']['raiseVal'],unit))
            temp.append("%s%s" % (int(rest_data[tca]['dft']['falling']['clearVal'])/10, '%') if unit == 'tenth %' else "%s%s" % (rest_data[tca]['dft']['falling']['clearVal'],unit))
            temp.append(str(int(rest_data[tca]['dft']['falling']['sustain'])+1))
            temp.append('Yes' if rest_data[tca]['dft']['falling']['is_set'] else 'No')
            results.append(temp)
        return results
