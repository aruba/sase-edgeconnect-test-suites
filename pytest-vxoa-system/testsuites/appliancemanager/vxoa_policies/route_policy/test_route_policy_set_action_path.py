import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicySetActionPath,
    pytest.mark.skip()
]
class TestRoutePolicySetActionPath(FlowsHelpers, unittest.TestCase):
    """
    Sel-1219:Verify function "path--set actions" works well for flows.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
    
    def verifyTunnelsUpCount(self, spsession, max_tun, loops=30, interval=15):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        enough_tunnels = False
        for i in range(loops):
            response = spsession.execute("show tunnel summary")
            count = response.count("Up - Active")
            self.step.genInfo("%s tunnels are created and up/active." % count)
            if count == max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")
        res_lines = response.split('\n')
        recp = re.compile('(\S+)\s+up    Up - Active\s+([0-9A-F\.]+)\s+')
        tun_name_ip = []
        for line in res_lines:
            mgps = recp.match(line)
            if mgps != None:
                tun_name_ip.append([mgps.group(1),mgps.group(2)])
        return tun_name_ip
        
    def test_RoutePolicySetActionPath(self):
        self.step.genStep('Add another tunnel between appliances.')
        cur_dpl_a = applianceGet(RestURL.DEPLOYMENT)
        cur_dpl_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        second_ips = []
        if cur_dpl_a['sysConfig']['mode'] == 'bridge':
            pre_itf_0 = 'bvi0'
            pre_itf_1 = 'bvi1'
            if len(cur_dpl_a['modeIfs']) != 1:
                assert_true(False, 'This test bed has not been configured IPs for bvi1, this case can not be continued.')
            else:
                first_ips = [cur_dpl_a['modeIfs'][0]['applianceIPs'][0]['ip'], cur_dpl_b['modeIfs'][0]['applianceIPs'][0]['ip']]
                second_ips = [cur_dpl_a['modeIfs'][1]['applianceIPs'][0]['ip'], cur_dpl_b['modeIfs'][1]['applianceIPs'][0]['ip']]
        else:
            pre_itf_0 = 'wan0'
            pre_itf_1 = 'wan1'
            if len(cur_dpl_a['modeIfs']) != 4:
                assert_true(False, 'This test bed has not been configured IPs for wan1, this case can not be continued.')
            else:
                first_ips = [cur_dpl_a['modeIfs'][2]['applianceIPs'][0]['ip'], cur_dpl_b['modeIfs'][2]['applianceIPs'][0]['ip']]
                second_ips = [cur_dpl_a['modeIfs'][3]['applianceIPs'][0]['ip'], cur_dpl_b['modeIfs'][3]['applianceIPs'][0]['ip']]
        response = self.spsessions[0].execute("show tunnel summary")
        count = response.count("Up - Active")
        tun_names = ['gms_' + self.sps[0]['name'].upper() + '_' + self.sps[1]['name'].upper(), 'gms_' + self.sps[1]['name'].upper() + '_' + self.sps[0]['name'].upper()]
        if count == 0:
            for i, spsession in enumerate(self.spsessions):
                tun_name_f = 'tunnelAF_' + str(i)
                spsession.execute('interface tunnel ' + tun_names[i] + ' create ' + first_ips[i] + ' ' + first_ips[-(i+1)] + ' 32 auto udp_sp')
                spsession.execute('interface tunnel ' + tun_names[i] + ' admin up')
                tun_name = 'tunnelA_' + str(i)
                spsession.execute('interface tunnel ' + tun_name + ' create ' + second_ips[i] + ' ' + second_ips[-(i+1)] + ' 32 auto udp_sp')
                spsession.execute('interface tunnel ' + tun_name + ' admin up')
        else:    
            for i, spsession in enumerate(self.spsessions):
                tun_name = 'tunnelA_' + str(i)
                spsession.execute('interface tunnel ' + tun_name + ' create ' + second_ips[i] + ' ' + second_ips[-(i+1)] + ' 32 auto udp_sp')
                spsession.execute('interface tunnel ' + tun_name + ' admin up')
        
        self.step.genStep("Verify two tunnels are up.")
        name_ips = self.verifyTunnelsUpCount(self.spsessions[0], max_tun=2)
        for ni in name_ips:
            if ni[1] == second_ips[1]:
                sec_tun_name = ni[0]
            if ni[1] != second_ips[1]:
                org_tun_name = ni[0]
        self.step.genStep("Wait for 20 secs.")
        time.sleep(20)
        
        self.step.genStep('Login appliance and open page route policy.')
        assert_true(Login().login())
        self.route = Route()
        self.els = dict(list(self.route.ens.items()) + list(self.route.be.el["vxoa_conf_route_policy"].items()))
        
        self.port = '9090'
        self.step.genStep('Add a route policy and set match with: Protocol:tcp, Ip/Subnet:tga, Port: "{}", and path of set action with "{}".'.format(self.port, 'load balance'))
        self.route.be.button(ui_name=self.els['button add_rule']).click()
        ipls = self.tgs[0]['datapath_ip'].split('.')
        ip_sub = ipls[0]+'.'+ipls[1]+'.0.0/16, '
        mc_str = 'Protocol tcp, ' + 'Source IP/Subnet ' + ip_sub + 'Port ' + str(self.port)
        self.route.tb.set(value={self.els['table hdr_match_criteria']: mc_str, self.els['table hdr_path']: 'load balance'})
        self.route.be.button(ui_name=self.els['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Generate a flow that match the rule.")
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], [self.port], protocol='tcp')
        
        self.step.genStep('Wait 120 seconds and send another flows in the same way.')
        time.sleep(120)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], [self.port], protocol='tcp')
        
        self.step.genStep('Get the flow detail from the Rest.')
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify the two flows are loaded balance between the two tunnels.')
        assert_equal(sorted([flow_info[0][27],flow_info[1][27]]), sorted([org_tun_name, sec_tun_name]))
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
        self.step.genStep('Change the path to bvi0 in the route policy.')
        self.route.tb.set(value={self.els['table hdr_path']: pre_itf_0})
        self.route.be.button(ui_name=self.els['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Generate a flow that match the rule.")
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], [self.port], protocol='tcp')
        
        self.step.genStep('Wait 120 seconds and send another flows in the same way.')
        time.sleep(120)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], [self.port], protocol='tcp')
        
        self.step.genStep('Get the flow detail from the Rest.')
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify the two flows are all use original tunnel.')
        assert_true(flow_info[0][27] == flow_info[1][27] == org_tun_name)
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
        self.step.genStep('Change the path to bvi1 in the route policy.')
        self.route.tb.set(value={self.els['table hdr_path']: pre_itf_1})
        self.route.be.button(ui_name=self.els['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Generate a flow that match the rule.")
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], [self.port], protocol='tcp')
        
        self.step.genStep('Wait 120 seconds and send another flows in the same way.')
        time.sleep(120)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], [self.port], protocol='tcp')
        
        self.step.genStep('Get the flow detail from the Rest.')
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify the two flows are all use second tunnel.')
        assert_true(flow_info[0][27] == flow_info[1][27] == sec_tun_name)
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
    def tearDown(self):
        try:
            self.step.genStep('Clear flows.')
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            
            self.step.genStep('Delete added tunnels.')
            for i, spsession in enumerate(self.spsessions):
                tun_name = 'tunnelA_' + str(i)
                spsession.execute('no interface tunnel ' + tun_name)
            clearAllTgInfos(self.tgs)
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
        
        
