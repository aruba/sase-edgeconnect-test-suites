import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicySetActionDest
]
class TestRoutePolicySetActionDest(FlowsHelpers, unittest.TestCase):
    """
    Sel-1217 : Verify a flow matched some criteria can be route to correct destination.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.org_maps = applianceGet(RestURL.ROUTE_MAPS)
        self.org_maps['options'] = {'activeMap': 'map1', "selectedMap":"map1","merge":False,"templateApply":False}
    
    def configLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)
        
    def test_RoutePolicySetActionDest(self):
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = list(lan_labels.keys())
        self.wan_labels = list(wan_labels.keys())
        self.step.genStep("Set wan0 interfaces of two appliance to {} and lan0 to {}.".format(self.wan_labels[0], self.lan_labels[1]))
        cur_setting = applianceGet(RestURL.DEPLOYMENT)
        self.org_setting = copy.deepcopy(cur_setting)
        cur_setting = self.gmsrest.changeInterfaceLabel(cur_setting, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting['sysConfig'], 'modeIfs':cur_setting['modeIfs'], 'dpRoutes':cur_setting['dpRoutes']})
        cur_setting_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        self.org_setting_b = copy.deepcopy(cur_setting_b)
        cur_setting_b = self.gmsrest.changeInterfaceLabel(cur_setting_b, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting_b['sysConfig'], 'modeIfs':cur_setting_b['modeIfs'], 'dpRoutes':cur_setting_b['dpRoutes']}, other_app = 'yes')
        
        self.step.genStep("Enable appliances local subnets.")
        list(map(lambda x: configLocalSubnetsSharing(x), self.spsessions))
        
        ol = 'ol-sel-1217'
        self.step.genStep("Add a new overlay {0}:\n\
                            Match Traffic: {1}\n\
                            Wan ports: {2}\n\
                            Internet Traffic: Drop.".format(ol, self.lan_labels[1], self.wan_labels[0]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":[]}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        
        self.step.genStep("Apply the overlay.")
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep('Login appliance and open page route policy.')
        assert_true(Login().login())
        self.route = Route()
        self.els = dict(list(self.route.ens.items()) + list(self.route.be.el["vxoa_conf_route_policy"].items()))
        
        self.port = '9090'
        dest_str = 'pass-through'
        self.step.genStep('Add a route policy and set match with: Protocol:tcp, Ip/Subnet:tga, Port: "{}", and destination of set action with "{}".'.format(self.port, dest_str))
        ipls = self.tgs[0]['datapath_ip'].split('.')
        ip_sub = ipls[0]+'.'+ipls[1]+'.0.0/16'
        cur_maps = applianceGet(RestURL.ROUTE_MAPS)
        new_rule = copy.deepcopy(cur_maps['data']['map1']['prio']['65535'])
        new_rule['set']['0']['auto_ena'] = False
        new_rule['set']['0']['passthru_ena'] = True
        new_rule['self'] = 10000
        new_rule ['match']['0']['protocol'] = 'tcp'
        new_rule ['match']['0']['src_ip'] = ip_sub
        new_rule ['match']['0']['either_port'] = str(self.port)
        cur_maps['data']['map1']['prio'].update({'10000':new_rule})
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep("Sleep 90 seconds and generate a flow that match the rule.")
        time.sleep(90)
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port], protocol='tcp')

        self.step.genStep('Get the flow detail from the Rest.')
        time.sleep(10)
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify "outbound tunnel" field for this flow in monitor is passthroug through checking rest url.')
        assert_true(dest_str in flow_info[0][27])
        assert_true(flow_info[0][27] == flow_info[0][29])
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
        self.step.genStep('Config destination of set action to an underlay tunnel.')
        test_app_name = self.sps[1]['name'].upper()
        underlay_name = uts = 'to_' + test_app_name + '_' + self.wan_labels[0] + '-' + self.wan_labels[0]
        overlay_name = ots = 'to_' + test_app_name + '_' + ol
        ols = ol
        uts_id = applianceGet(RestURL.TUNNEL_ALIASES_ID % uts)[0]['id']
        new_rule['set']['0']['passthru_ena'] = False
        new_rule['set']['0']['tun_pri'] = uts_id
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep("Generate a flow that match the rule.")
        time.sleep(10)
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port], protocol='tcp')

        self.step.genStep('Get the flow detail from the Rest.')
        time.sleep(6)
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify "outbound tunnel" field for this flow in monitor is "{}" checking rest url.'.format(underlay_name))
        assert_true(flow_info[0][27] == flow_info[0][29] == underlay_name)
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
        self.step.genStep('Config destination of set action to an overlay tunnel.')
        ots_id = applianceGet(RestURL.BONDEDTUNNELS_ALIASES_ID % ots)[0]['id']
        new_rule['set']['0']['tun_pri'] = ots_id
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep("Generate a flow that match the rule.")
        time.sleep(10)
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port], protocol='tcp')

        self.step.genStep('Get the flow detail from the Rest.')
        time.sleep(6)
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify "outbound tunnel" field for this flow in monitor is "{}" checking rest url.'.format(overlay_name))
        assert_true(flow_info[0][27] == flow_info[0][29] == overlay_name)
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
        self.step.genStep('Config destination of set action to a peer.')
        new_rule['set']['0']['auto_mod'] = 'balance'
        new_rule['set']['0']['peer'] = test_app_name
        new_rule['set']['0']['tun_pri'] = ''
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep("Generate a flow that match the rule.")
        time.sleep(10)
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port], protocol='tcp')

        self.step.genStep('Get the flow detail from the Rest.')
        time.sleep(6)
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify this flow is send to appliance B checking UI.')
        mft = CurrentFlows()
        time.sleep(2)
        tb_dt = mft.tb.data()
        flow_cnt = 0
        for dt in tb_dt:
            if dt[3] == self.port:
                assert_true(test_app_name in dt[9])
                flow_cnt += 1
        assert_equal(flow_cnt, 1)
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
        self.step.genStep('Config destination of set action to overlay.')
        self.route.menu.select()
        time.sleep(2)
        new_rule['set']['0']['auto_mod'] = 'overlay'
        new_rule['set']['0']['peer'] = ''
        new_rule['set']['0']['auto_ena'] = True
        oids = applianceGet(RestURL.OVERLAYS_CONFIG)
        for oid in oids:
            if oid['name'] == ols:
                nm_id = oid['id']
        new_rule['set']['0']['auto_overlay'] = nm_id
        appliancePost(RestURL.ROUTE_MAPS, cur_maps)
        
        self.step.genStep("Generate a flow that match the rule.")
        time.sleep(10)
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port], protocol='tcp')

        self.step.genStep('Get the flow detail from the Rest.')
        time.sleep(6)
        flow_info = self.getFlows(ports=[self.port])
        self.step.genInfo('flow info====%s.'%flow_info)

        self.step.genStep('Verify "outbound tunnel" field for this flow in monitor is "{}" checking UI.'.format(overlay_name))
        mft.menu.select()
        time.sleep(2)
        tb_dt = mft.tb.data()
        flow_cnt = 0
        for dt in tb_dt:
            if dt[3] == self.port:
                assert_true(overlay_name == dt[9] == dt[10])
                flow_cnt += 1
        assert_equal(flow_cnt, 1)
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            self.step.genStep("Restore every setting about overlay.")
            [lambda x: configLocalSubnetsSharing(x, 'disable') for x in self.spsessions]
            self.gmsrest.removeApplyOverlay()
            time.sleep(10)
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[]})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting['sysConfig'], 'modeIfs':self.org_setting['modeIfs'], 'dpRoutes':self.org_setting['dpRoutes']})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting_b['sysConfig'], 'modeIfs':self.org_setting_b['modeIfs'], 'dpRoutes':self.org_setting_b['dpRoutes']}, other_app = 'yes')
            self.step.genStep('Restore route policy setting.')
            appliancePost(RestURL.ROUTE_MAPS, self.org_maps)
        
        
