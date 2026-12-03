from api.appliancemanager.policy import Policy
from api.common.appliancerestsession import RestURL, applianceGet
import logging
logger=logging.getLogger(__name__)

class Route(Policy):
    def __init__(self):
        super(Route, self).__init__(["Configuration", "Route Policies"])
        self.el = self.be.el['vxoa_conf_route_policy']
        self.tb(index=self.el['table hdr_prio'])
        self.rest = RestURL.ROUTE_MAPS
        
    def getTunnelList(self, other_app='no'):
        tunnels = [x['alias'] for x in list(applianceGet(RestURL.TUNNELS, other_app).values())]
        logger.info("Tunnels: %s" % tunnels)
        return tunnels
        
    def parseRouteRest(self, rest):
        results = {}
        results['Active Map'] = rest['options']['activeMap']
        for map_name in list(rest['data'].keys()):
            results[map_name] = []
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                dest = ''
                path = ''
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
                results[map_name].append([str(rule['self']), desc, 'Destination ' + dest + ', Path ' + pth + ', Fallback ' + down, rule['comment']])
        return results
        
    def parseRest(self, rest):
        return self.parseRouteRest(rest)
