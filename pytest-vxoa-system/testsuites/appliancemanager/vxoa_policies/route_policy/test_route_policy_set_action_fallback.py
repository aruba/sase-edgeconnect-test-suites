import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re, copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicySetActionFallback
]
class TestRoutePolicySetActionFallback(FlowsHelpers, unittest.TestCase):
    """
    Sel-1218:Verify function fallback works well for flows.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.org_maps = applianceGet(RestURL.ROUTE_MAPS)
        self.org_maps['options'] = {'activeMap': 'map1', "selectedMap":"map1","merge":False,"templateApply":False}
    
    def getOutboundTunnel(self, dest_ip, protocol='icmp', port='0'):
        self.step.genStep('Get the flow detail from the Rest.')
        flows_info = self.getFlows(ports=[port])
        self.step.genInfo('flow info====%s.'%flows_info)
        for flow in flows_info:
            if flow[3] == protocol and flow[16] == dest_ip:
                ob_tn = flow[27]
        return ob_tn
   
    def test_RoutePolicySetActionFallback(self):
        self.step.genStep('Login appliance and open page route policy.')
        assert_true(Login().login())
        self.route = Route()
        self.els = dict(list(self.route.ens.items()) + list(self.route.be.el["vxoa_conf_route_policy"].items()))
        
        tuns_cfg = applianceGet(RestURL.TUNNELS_CONFIG_AND_STATE)
        tun_name = None
        for cfg in tuns_cfg:
            if 'Up - ' in tuns_cfg[cfg]['status'] or 'up - ' in tuns_cfg[cfg]['status']:
                self.tun_name = tun_name = tuns_cfg[cfg]['alias']
                break
        assert_not_equal(tun_name, None, 'No Up tunnels, exit!')

        self.step.genStep('Add a route policy and set match with: Protocol:icmp, Ip/Subnet:tga, and destination and '
                          'fallback of set action with "{}" and "{}".'.format(tun_name, 'pass-through'))
        ipls = self.tgs[0]['datapath_ip'].split('.')
        ip_sub = ipls[0]+'.'+ipls[1]+'.0.0/16'
        cur_maps = applianceGet(RestURL.ROUTE_MAPS)
        new_rule = copy.deepcopy(cur_maps['data']['map1']['prio']['65535'])
        new_rule['set']['0']['auto_ena'] = False
        tn_id = applianceGet(RestURL.TUNNEL_ALIASES_ID % tun_name)[0]['id']
        new_rule['set']['0']['tun_pri'] = tn_id
        new_rule['self'] = 10000
        new_rule ['match']['0']['protocol'] = 'icmp'
        new_rule ['match']['0']['src_ip'] = ip_sub
        cur_maps['data']['map1']['prio'].update({'10000':new_rule})
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep("Ping from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep('Verify outbound tunnel for this ping flow is "{}".'.format(tun_name))
        time.sleep(6)
        outbound_tunnel = self.getOutboundTunnel(self.tgs[1]['datapath_ip'])
        assert_equal(outbound_tunnel, tun_name)
        
        self.step.genStep('Down this tunnal in the cli on appliance A.')
        self.spsessions[0].execute('interface tunnel ' + tun_name + ' admin down')
        
        self.step.genStep('Verify outbound tunnel for this ping flow is "pass-through".')
        time.sleep(30)
        outbound_tunnel = self.getOutboundTunnel(self.tgs[1]['datapath_ip'])
        assert_true("pass-through" in outbound_tunnel)
        
        self.step.genStep('Verify this ping is still reachable.')
        flow_info = self.getFlows(other_app='yes', ports=['0'])
        ping_num = len(flow_info)
        assert_true(ping_num >= 1)
        
        self.step.genStep('Set fallback to drop.')
        new_rule['set']['0']['down_action'] = 'drop'
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep('Verify outbound tunnel for this ping flow is "Policy drop".')
        time.sleep(30)
        outbound_tunnel = self.getOutboundTunnel(self.tgs[1]['datapath_ip'])
        assert_equal(outbound_tunnel, "Policy drop")
        
        self.step.genStep('Verify this ping is not reachable.')
        time.sleep(30)
        flow_info = self.getFlows(other_app='yes', ports=['0'])
        assert_true(len(flow_info) == ping_num-1)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            self.spsessions[0].execute('interface tunnel ' + self.tun_name + ' admin up')
            
            self.step.genStep('Clear flows.')
            pingAbort(self.tgs[0])
            list(map(lambda x: x.close(), self.spsessions))
            
            self.step.genStep('Delete all route policies.')
            self.route.tb.delete()
            self.route.be.button(ui_name=self.els['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            Logout().logout()
            
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            appliancePost(RestURL.ROUTE_MAPS, self.org_maps)
        
        
