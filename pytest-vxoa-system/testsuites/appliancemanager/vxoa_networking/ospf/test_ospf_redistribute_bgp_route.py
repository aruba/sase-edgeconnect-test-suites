import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.vrcli import getVRRoutesDict, createSpecificVRInfo, clearAllVRInfo

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_redistribute_bgp_route
]
class TestOSPFRedistributeBgpRoute(unittest.TestCase):
    """
    VXOA-44679:Verify function "Redistribute BGP routes to OSPF" works well.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        self.peer_app = self.drive_data['test_apps'][0]
        test_app_obj = ApMgmGlobals.getApplianceByIndex(self.test_app)
        self.peer_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.peer_app))
        self.app_ses = ApplianceSession(test_app_obj)
        assert_true(Login(test_app_obj).login())
        
    def test_ospf_redistribute_bgp_route(self):
        self.step.genStep('Add routes in appliances A and B to make sure the BGP can be established.')
        route_cmd_a = ('ip route {0} {1} bvi0 1 0.0.0.0').format(self.drive_data['vb_wan_sub'][0], self.drive_data['va_nh'][0])
        self.peer_ses.execute(route_cmd_a)
        route_cmd_b = ('ip route {0} {1} wan0 1 0.0.0.0').format(self.drive_data['va_lan_sub'][0], self.drive_data['vb_wan_nh'][0])
        self.app_ses.execute(route_cmd_b)
        
        self.step.genStep('Enable BGP function and add a bgp peer(appliance A) in appliance B.')
        bgp_cmd_b = ['bgp asn 102', 'bgp neighbor {} remote-as 100 branch'.format(self.drive_data['va_lan_ip'][0]), 'bgp router-id {}'.format(self.drive_data['vb_wan_ip'][0]), 'bgp enable']
        for cmd in bgp_cmd_b:
            self.app_ses.execute(cmd)
        
        self.step.genStep('Enable BGP function and add a bgp peer(appliance B) in appliance A.')
        bgp_cmd_a = ['bgp asn 100', 'bgp neighbor {} remote-as 102 branch'.format(self.drive_data['vb_wan_ip'][0]), 'bgp router-id {}'.format(self.drive_data['va_lan_ip'][0]), 'bgp enable']
        for cmd in bgp_cmd_a:
            self.peer_ses.execute(cmd)
        
        self.step.genStep('Add a test route in appliance A.')
        test_route = (lab_credentials.get('ip_3076') + '/24')
        self.test_route_cmd = 'subnet {0} nexthop {1}'.format(test_route, self.drive_data['va_nh'][0])
        self.peer_ses.execute(self.test_route_cmd)
        for opt in [' advertize disable', ' advertize-bgp enable', ' advertize-ospf disable']:
            self.peer_ses.execute(self.test_route_cmd + opt)

        self.step.genStep('Disable "Use shared subnet information." in applaince A.')
        data = applianceGetByIndex(RestURL.SYSTEM,'a')
        self.org_dt = copy.deepcopy(data)
        data['auto_subnet']['self'] = False
        appliancePostByIndex(RestURL.SYSTEM, data, 'a')

        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)

        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Enable redistribute local router.')
        ckb_rlr = ospf.be.checkbox(ui_name=ospf.el['checkbox rbrto_ctn'])
        ckb_rlr.set(True)
        
        self.step.genStep('Click button "Add" to add an interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(8)
        
        self.step.genStep(('Set area ID as "' + lab_credentials.get('ip_0001') + '" and click button "Add".'))
        add_dlg = ospf.be.icon(attr=ospf.el['icon dialog_add_intf'])
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=add_dlg.xpath).set((lab_credentials.get('ip_0001')))
        ospf.be.button(ui_name=ospf.el['button add'], section=add_dlg.xpath).click()
        self.vrs_name = ['awa-vr3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        
        mtc_ty = ospf.be.select(ui_name=ospf.el['select bgp_mt'], section=ospf.el['checkbox rbrto_ctn'])
        metric_emt = ospf.be.inputbox(ui_name=ospf.el['inputbox bgp_metric'], section=ospf.el['checkbox rbrto_ctn'])
        tag_emt = ospf.be.inputbox(ui_name=ospf.el['inputbox bgp_tag'], section=ospf.el['checkbox rbrto_ctn'])
        for metric, tag, ty_value in [random.randint(0, 4294967295), random.randint(0, 4294967295), 'E1'], [random.randint(0, 4294967295), random.randint(0, 4294967295), 'E2']:
            self.step.genStep('Select metric type as "{2}", set "Metric" as {0} and tag as {1}.'.format(metric, tag, ty_value))
            mtc_ty.set(ty_value)
            metric_emt.set(metric)
            tag_emt.set(tag)
            
            self.step.genStep('Apply and verify success message is given.')
            ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(1)
            assert_true(ospf.be.text(ui_name=ospf.el['text apply_success']).is_displayed())
            time.sleep(90)
            
            self.step.genStep('Verify setting about "redistribution" is saved through checking rest URL and web UI.')
            assert_equal(True, ckb_rlr.value)
            assert_equal(str(metric), metric_emt.value)
            assert_equal(str(tag), tag_emt.value)
            assert_equal(ty_value, mtc_ty.value)
            sys_cfg = applianceGetByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.drive_data['test_apps'][1])
            assert_equal(True, sys_cfg['redistBgp'])
            assert_equal(metric, sys_cfg['bgpRedistMetric'])
            assert_equal(tag, sys_cfg['bgpRedistTag'])
            if ty_value == 'E1':
                ty_v = 1
            else:
                ty_v = 2
            assert_equal(ty_v, sys_cfg['bgpRedistMetricType'])
            
            self.step.genStep('Verify the state of OSPF neighbor become to FULL finally.')
            ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(3)
            ospf.waitWaitingDialogInvisiable()
            assert_equal('Full', ospf.tb_nb.data(columns=[ospf.el['table nbr_state']], included=True)[0][0])
            
            self.step.genStep('Check from other ospf router and verify the BGP routes is redistributed correctly.')
            olr = getVRRoutesDict(self.vrs[0]['vr_sess'])['ospf']
            assert_true(test_route in olr)
            assert_equal(ty_value, olr[test_route]['metric_type'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Delete routes in test appliances.')
            self.app_ses.execute("no ip route %s" % self.drive_data['va_lan_sub'][0])
            self.peer_ses.execute("no ip route %s" % self.drive_data['vb_wan_sub'][0])

            self.step.genStep('Restore "Use shared subnet information." in applaince A.')
            appliancePostByIndex(RestURL.SYSTEM, self.org_dt, 'a')

            self.step.genStep('Disable BGP in test appliances.')
            self.peer_ses.execute("no bgp neighbor %s" % self.drive_data['vb_wan_ip'][0])
            self.peer_ses.execute("bgp disable")
            self.app_ses.execute("no bgp neighbor %s" % self.drive_data['va_lan_ip'][0])
            self.app_ses.execute("bgp disable")
            self.app_ses.close()
            
            self.step.genStep('Delete test route in appliance A.')
            self.peer_ses.execute("no %s" % self.test_route_cmd)
            self.peer_ses.close()
            
            appliancePostByIndex(RestURL.OSPF_CONFIG_INTF, {}, self.test_app)
            appliancePostByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg, self.test_app)
            clearAllVRInfo(self.vrs)
            Sel().quit()
