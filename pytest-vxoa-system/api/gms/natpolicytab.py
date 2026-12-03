from .report import TabReport
from api.common.appliancerestsession import applianceGet,RestURL


class NatpolicyTab(TabReport):
    """
    Load nat plicy tab from UI
    """
    def __init__(self,default_view=True):
        super(NatpolicyTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_nat_policy']]
        self.el = self.be.el['gms_nat_policy']
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_nat_policy_basic']
            self.rest = RestURL.NAT_ALL
        else:
            self.el = self.be.el['gms_nat_policy_advanced']
            self.rest = RestURL.NAT_MAPS
        self.tb(index=self.el['table appliance_name'])

    def parseRest(self, rest):
        if self.default_view:
            return self.parseDbBasic(rest)
        else:
            return self.parseDbAdvanced(rest)

    def parseDbBasic(self, rest):
        '''
        Return: [[u'yes', u'auto', u'No', u'yes', u'auto', u'No']]
        '''
        return [['Yes' if rest['inbound']['enable'] else 'No',rest['inbound']['ipaddr'],'Yes' if rest['inbound']['fallback'] else 'No','Yes' if rest['outbound']['enable'] else 'No',rest['outbound']['ipaddr'],'Yes' if rest['outbound']['fallback'] else 'No']]

    def parseDbAdvanced(self, rest):
        '''
        Return: ['map1 (active)', u'65535', u'Match Everything', u'no-nat', u'none', u'auto', u'No', u'']
        '''
        active_map = rest['options']['activeMap']
        pri_id = list(rest['data'][active_map]['prio'].keys())[0]
        results =[[active_map+' (active)',pri_id,'Match Everything',rest['data'][active_map]['prio'][pri_id]['set']['0']['nat_type'],rest['data'][active_map]['prio'][pri_id]['set']['0']['nat_dir'],rest['data'][active_map]['prio'][pri_id]['set']['0']['nat_ip'],'Yes' if rest['data'][active_map]['prio'][pri_id]['set']['0']['nat_ip_fallback'] else 'No',rest['data'][active_map]['prio'][pri_id]['comment']]]
        return results

    def parseDbDynamic(self,curr_name, rest):
        """
        :param rest:
        :return: [u'map1 (active)', u'40037', u'Protocol ip,  Dest IP/Subnet <redacted-ip>/28', u'source-nat', u'inbound',u'tunnel', u'No', u'']
        """
        results=[]
        rest_advanced = applianceGet(self.rest, other_app='no')
        active_map = rest_advanced['options']['activeMap']
        for i in list(rest[active_map].keys()):
            results.append([curr_name.upper(),active_map+' (active)',i,'Protocol ip, '+' Dest IP/Subnet '+ rest[active_map][i]['match']['0']['dst_ip'],rest[active_map][i]['set']['0']['nat_type'],rest[active_map][i]['set']['0']['nat_dir'],rest[active_map][i]['set']['0']['nat_ip'].split('_')[0],'Yes' if rest[active_map][i]['set']['0']['nat_ip_fallback'] else 'No',''])
        return results