import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.vrcli import getVRRoutesDict, createSpecificVRInfo, clearAllVRInfo

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_redistribute_spp_route
]
class TestOSPFRedistributeSppRoute(unittest.TestCase):
    """
    VXOA-44680:Verify function "Redistribute Ecorg peers routes to OSPF" works well.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        self.peer_app = self.drive_data['test_apps'][0]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        self.peer_ses = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.peer_app))
        assert_true(Login().login())
        
    def test_ospf_redistribute_spp_route(self):
        self.step.genStep('Create a tunnel to appliance B in appliance A.')
        self.peer_ses.execute(('interface tunnel gms_AWA-VX1000A_AWA-VX2000B create ' + lab_credentials.get('ip_0653') + ' ' + lab_credentials.get('ip_0688') + ' 32 auto udp'))
        self.peer_ses.execute('interface tunnel gms_AWA-VX1000A_AWA-VX2000B admin up')
        
        self.step.genStep('Enable function "Automatically advertise local subnets" in peer appliance.')
        en_rt_dt = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True,"add_local_metric":50,"redist_bgp":False,"redist_ospf":False,"redist_ospf_metric":0,"redist_ospf_filter":0}}
        appliancePostByIndex(RestURL.SYSTEM, en_rt_dt, self.peer_app)

        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        intf1 = self.drive_data['intf_ip'][0]
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Enable redistribute local router.')
        ckb_rlr = ospf.be.checkbox(ui_name=ospf.el['checkbox rsrto_ctn'])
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
        
        mtc_ty = ospf.be.select(ui_name=ospf.el['select spp_mt'], section=ospf.el['checkbox rsrto_ctn'])
        metric_emt = ospf.be.inputbox(ui_name=ospf.el['inputbox spp_metric'], section=ospf.el['checkbox rsrto_ctn'])
        tag_emt = ospf.be.inputbox(ui_name=ospf.el['inputbox spp_tag'], section=ospf.el['checkbox rsrto_ctn'], num=2)
        for metric, tag, ty_value in [random.randint(0, 4294967295), random.randint(0, 4294967295), 'E1'], [random.randint(0, 4294967295), random.randint(0, 4294967295), 'E2']:
            self.step.genStep('Select metric type as "{2}", set "Metric" as {0} and tag as {1}.'.format(metric, tag, ty_value))
            mtc_ty.set(ty_value)
            metric_emt.set(metric)
            tag_emt.set(tag)
            
            self.step.genStep('Apply and verify it succeed.')
            ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(2)
            ospf.waitWaitingDialogInvisiable()
            assert_false(ospf.be.button(ui_name=ospf.el['button cancel_ctn']).is_enabled())
            time.sleep(90)
            
            self.step.genStep('Verify setting about "redistribution" is saved through checking rest URL and web UI.')
            assert_equal(True, ckb_rlr.value)
            assert_equal(str(metric), metric_emt.value)
            assert_equal(str(tag), tag_emt.value)
            assert_equal(ty_value, mtc_ty.value)
            sys_cfg = applianceGetByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.drive_data['test_apps'][1])
            assert_equal(True, sys_cfg['redistSubnetShare'])
            assert_equal(metric, sys_cfg['subnetShareRedistMetric'])
            assert_equal(tag, sys_cfg['subnetShareRedistTag'])
            if ty_value == 'E1':
                ty_v = 1
            else:
                ty_v = 2
            assert_equal(ty_v, sys_cfg['subnetShareRedistMetricType'])
            
            self.step.genStep('Verify the state of OSPF neighbor become to FULL finally.')
            ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(3)
            assert_equal('Full', ospf.tb_nb.data(columns=[ospf.el['table nbr_state']], included=True)[0][0])
            
            self.step.genStep('Check from other ospf router and verify the Ecorg Peer routes is redistributed correctly.')
            time.sleep(15)
            olr = getVRRoutesDict(self.vrs[0]['vr_sess'])['ospf']
            assert_true(self.drive_data['peer_route'][0] in olr)
            assert_equal(ty_value, olr[self.drive_data['peer_route'][0]]['metric_type'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.peer_ses.close()
            dis_rt_dt = {"auto_subnet":{"self":True,"add_local_lan":False,"add_local_wan":False,"add_local_metric":50,"redist_bgp":False,"redist_ospf":False,"redist_ospf_metric":0,"redist_ospf_filter":0}}
            appliancePostByIndex(RestURL.SYSTEM, dis_rt_dt, self.peer_app)
            appliancePostByIndex(RestURL.OSPF_CONFIG_INTF, {}, self.test_app)
            appliancePostByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg, self.test_app)
            clearAllVRInfo(self.vrs)
            Sel().quit()
