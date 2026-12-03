import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_be_disabled
]
class TestOSPFBeDisabled(unittest.TestCase):
    """
    VXOA-44683:Verify OSPF router can be disabled immediately.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_be_disabled(self):
        self.ospf = ospf = ConfOspf()
        static_route = (lab_credentials.get('ip_3048') + '/24')
        self.step.genStep('Add a static route "{}".'.format(static_route))
        #route_rd = {"prefix":{static_route:{"advert":False,"advert_bgp":False,"advert_ospf":True,"nhop":{"<redacted-ip>":{"metric":50,"comment":"VXOA-44683"}}}}}
        self.routes = ospf.addStaticRoute(static_route, self.test_app)
        
        self.step.genStep('Set up an OSPF router.')
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Enable redistribute local router.')
        ckb_rlr = ospf.be.checkbox(ui_name=ospf.el['checkbox rlrto_ctn'])
        ckb_rlr.set(True)
        
        self.step.genStep('Add a lan interface and apply.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.select(ui_name=ospf.el['select interface'], section=dlg_sec).set(self.drive_data['intf_ip'][0])
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=dlg_sec).set(self.drive_data['area_id'][0])
        ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(60)
        
        self.step.genStep('Wait some time and verify the state of ospf is Full.')
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
        ospf.waitWaitingDialogInvisiable()
        time.sleep(35)
        assert_equal(['Full'], ospf.tb_nb.data(columns=[ospf.el['table nbr_state']], included=True)[0])
        
        self.step.genStep('Verify some routes are learned from OSPF peer.')
        ospf.be.link(ui_name=ospf.el['link widget_routes_hdr'], section=ospf.el['text title_hdr']).click(2)
        ospf.be.button(ui_name=ospf.be.el['vxoa_conf_routes_tab']['button ospf_learned']).click(0.5)
        assert_true(len(ospf.tb.data()) > 5)
        
        self.step.genStep('Verify the static route is learned by ospf peer.')
        self.vrs_name = ['awa-vr3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        olr = getVRRoutes(self.vrs[0]['vr_sess'], 'OSPF')['ospf'][0]
        assert_equal(olr, static_route)
        
        self.step.genStep('Disable OSPF route in web page.')
        ospf.menu.select()
        ospf.be.switch(ui_name=ospf.el['switch enable_ospf']).set(False)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(60)
        
        self.step.genStep('Verify all other web elements are disabled.')
        assert_true('disabledOpacity' in ospf.be.icon(attr=ospf.el['icon db_css'], num=1).attr_class)
        assert_true('disabledOpacity' in ospf.be.icon(attr=ospf.el['icon db_css'], num=2).attr_class)
        assert_true('disabledOpacity' in ospf.be.icon(attr=ospf.el['icon db_css'], num=3).attr_class)
        assert_true('disabledOpacity' in ospf.be.icon(attr=ospf.el['icon db_css'], num=4).attr_class)
        
        self.step.genStep('Verify table of OSPF neighbor is empty.')
        assert_equal([], ospf.tb_nb.data())
        
        self.step.genStep('Verify routes learned from OSPF peer is cleared.')
        ospf.be.link(ui_name=ospf.el['link widget_routes_hdr'], section=ospf.el['text title_hdr']).click(2)
        ospf.be.button(ui_name=ospf.be.el['vxoa_conf_routes_tab']['button def_learned']).click(0.5)
        assert_true(len(ospf.tb.data()) == 0)
        
        self.step.genStep('Wait some time and verify the OSPF router is deleted from neighbor list through checking peer router.')
        olr = getVRRoutes(self.vrs[0]['vr_sess'], 'OSPF')['ospf']
        assert_equal(olr, [])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Restore everything.')
            appliancePostByIndex(RestURL.SUBNETS3_CONFIGURED, self.routes, self.test_app)
            appliancePost(RestURL.OSPF_CONFIG_INTF, {})
            appliancePost(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg)
            Sel().quit() 
        
        
