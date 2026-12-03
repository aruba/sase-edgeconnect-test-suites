from .report import TabReport
from api.common.utils import netmaskConvertor
from api.common.appliancerestsession import RestURL

class RoutePolicyTab(TabReport):
    """
    Load Route Policy tab from UI
    """
    def __init__(self):
        super(RoutePolicyTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_route_policy']]
        self.el = self.be.el['gms_route_policy']
        self.rest = RestURL.ROUTE_MAPS
        
    def parseRest(self, rest):
        results = []
        for map_name in list(rest['data'].keys()):
            map_name_ui = "%s (active)" % map_name if map_name == rest['options']['activeMap'] else map_name
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                path = ''
                dest = ''
                if rule['set']['0']['peer']:
                    dest = rule['set']['0']['peer']
                    path = rule['set']['0']['auto_mod']
                elif rule['set']['0']['auto_ena']:
                    dest = 'auto optimized'
                    path = rule['set']['0']['auto_mod']
                elif rule['set']['0']['tun_pri']:
                    dest = rule['set']['0']['tun_pri']
                elif rule['set']['0']['drop_ena']:
                    dest = 'drop'
                elif not rule['set']['0']['passthru_shape_ena']:
                    dest = 'pass-through-unshaped'
                else:
                    dest = 'pass-through'
                if path == 'balance':
                    pth = 'load balance'
                elif path == 'preferred-if':
                    pth = '%s preferred' % rule['set']['0']['auto_prefif']
                else:
                    pth = path
                down = rule['set']['0']['down_action']
                results.append([map_name_ui, str(rule['self']), desc, dest, pth, down, rule['comment']])
        return results
