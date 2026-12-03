import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.vrcli import getVRRoutesDict, createSpecificVRInfo, clearAllVRInfo

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_redistribute_local_route
]
class TestOSPFRedistributeLocalRoute(unittest.TestCase):
    """
    VXOA-44681:Verify function "Redistribute local routes to OSPF" works well.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_redistribute_local_route(self):
        self.ospf = ospf = ConfOspf()
        static_route = (lab_credentials.get('ip_3048') + '/24')
        self.step.genStep('Add a static route "{}".'.format(static_route))
        self.routes = ospf.addStaticRoute(static_route, self.test_app)

        self.step.genStep('Enable OSPF function.')
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Enable redistribute local router.')
        ckb_rlr = ospf.be.checkbox(ui_name=ospf.el['checkbox rlrto_ctn'])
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
        
        mtc_ty = ospf.be.select(ui_name=ospf.el['select lr_mt'], section=ospf.el['checkbox rlrto_ctn'])
        metric_emt = ospf.be.inputbox(ui_name=ospf.el['inputbox lr_metric'], section=ospf.el['checkbox rlrto_ctn'])
        tag_emt = ospf.be.inputbox(ui_name=ospf.el['inputbox lr_tag'], section=ospf.el['checkbox rlrto_ctn'], num=2)
        for metric, tag, ty_value in [random.randint(0, 4294967295), random.randint(0, 4294967295), 'E1'], [random.randint(0, 4294967295), random.randint(0, 4294967295), 'E2']:
            self.step.genStep('Select metric type as "{2}", set "Metric" as {0} and tag as {1}.'.format(metric, tag, ty_value))
            mtc_ty.set(ty_value)
            metric_emt.set(metric)
            tag_emt.set(tag)
            
            self.step.genStep('Apply and verify success message is given.')
            ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(0.5)
            assert_true(ospf.be.text(ui_name=ospf.el['text apply_success']).is_displayed())
            time.sleep(80)
            
            self.step.genStep('Verify setting about "redistribution" is saved through checking rest URL and web UI.')
            assert_equal(True, ckb_rlr.value)
            assert_equal(str(metric), metric_emt.value)
            assert_equal(str(tag), tag_emt.value)
            assert_equal(ty_value, mtc_ty.value)
            sys_cfg = applianceGetByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.drive_data['test_apps'][1])
            assert_equal(True, sys_cfg['redistLocal'])
            assert_equal(metric, sys_cfg['localRedistMetric'])
            assert_equal(tag, sys_cfg['localRedistTag'])
            if ty_value == 'E1':
                ty_v = 1
            else:
                ty_v = 2
            assert_equal(ty_v, sys_cfg['localRedistMetricType'])
            
            self.step.genStep('Verify the state of OSPF neighbor become to FULL finally.')
            ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
            assert_equal('Full', ospf.tb_nb.data(columns=[ospf.el['table nbr_state']], included=True)[0][0])
            
            self.step.genStep('Check from other ospf router and verify the local routes is redistributed correctly.')
            time.sleep(15)
            olr = getVRRoutesDict(self.vrs[0]['vr_sess'])['ospf']
            assert_true(static_route in olr)
            assert_equal(ty_value, olr[static_route]['metric_type'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            appliancePostByIndex(RestURL.SUBNETS3_CONFIGURED, self.routes, self.test_app)
            appliancePostByIndex(RestURL.OSPF_CONFIG_INTF, {}, self.test_app)
            appliancePostByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg, self.test_app)
            clearAllVRInfo(self.vrs)
            Sel().quit()
