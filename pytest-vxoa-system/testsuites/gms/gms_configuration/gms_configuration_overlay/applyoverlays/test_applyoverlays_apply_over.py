import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.applyoverlays,
    pytest.mark.test_applyoverlays_apply_over,
    pytest.mark.sanity_test
]
class TestApplyOverlaysApplyOver(unittest.TestCase):
    """
    Verify Apply overlays page apply over function
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = ApplyOverlays()
        self.page = BusinessIntentOverlaysTab()
        self.app = ApMgmGlobals.getAppliance()
        self.gmsrest = GmsRest()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        
    def test_ApplyOverlays_Apply_over(self):
        self.tree = DynaTree()  
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        self.step.genStep("add a new busniess intent overlays under this page")
        time.sleep(2)
        self.page.be.link(ui_name=self.page.el['link def_add_name'],section=self.page.el['text def_overly_name']).click(2)
        self.bt_name = genRandomChar('alphabet', 10)
        self.page.be.inputbox(ui_name=self.page.el['inputbox overlay_name'], section=self.page.el['text text_create_overlay']).set(self.bt_name)
        self.page.be.button(ui_name=self.page.el['button add_overlay_name'], section=self.page.el['text text_create_overlay']).click(1)
        self.report.waitWaitingDialogInvisiable()
        assert_true(self.page.be.text(ui_name=self.page.el['text message_save_as_succ']).is_displayed())
        
        self.step.genStep("turn to page into apply over and add checkbox overlay")
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
        self.report.be.checkbox(ui_name=self.bt_name,section=self.report.be.icon(attr=self.report.el['icon app_remove']).xpath).set(True)
        
        assert_true(self.report.be.button(ui_name=self.report.el['button apply'],section=self.report.be.icon(attr=self.report.el['icon app_remove']).xpath).is_enabled())
        
        self.add_ch = [['Add'+' ' +self.bt_name]]
        self.tr_report = self.report.tb.data(columns=self.report.el['table over_ch'])
        self.data_pre = self.report.tb.data(columns=self.report.el['table over_pre'])
        
        self.step.genInfo('Exp add_ch: %s, ui report: %s.' % (self.add_ch, self.tr_report))
        assert_true(assertRecordsEqual(self.add_ch,self.tr_report))
        assert_true([self.bt_name] not in self.data_pre)

        self.step.genInfo("apply changes")
        self.report.be.button(ui_name=self.report.el['button apply'],section=self.report.be.icon(attr=self.report.el['icon app_remove'])).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text sub_title'],section=self.report.be.icon(attr=self.report.el['icon sub_app'],ignore_hidden=True).xpath).is_displayed())
        
        self.step.genStep('click apply again in confirm page')
        self.report.be.button(ui_name=self.report.el['button apply'],section=self.report.be.icon(attr=self.report.el['icon sub_app'],ignore_hidden=True).xpath).click(1)

        assert_true(self.report.be.text(ui_name=self.report.el['text app_over']).is_displayed())
        
        self.data = self.report.tb.data(columns=self.report.el['table over_pre'])
        assert_true([self.bt_name] in self.data)
        
        self.whole_data = self.report.tb.data(columns=[self.report.el['table app_host'],self.report.el['table app_ip'],self.report.el['table over_pre']])
        
        rest_data = self.gmsrest.getApplyOverlays()
        result_id = self.gmsrest.getOverlays(id = list(rest_data.keys())[0])
        use_name = result_id['name']
        self.appname = getGmsRestSession(GmsRestURL.APPLIANCE)
        for data in self.appname:
            if data['id'] == list(rest_data.values())[0][0]: 
                self.ip = data['ip']
                self.name_add = data['hostName']
        expect_data =[[self.name_add,self.ip,use_name]]
            
        self.step.genInfo("Exp whole data: %s, restapi data: %s." % (self.whole_data, expect_data))
        
        assert_true(assertRecordsEqual(self.whole_data, expect_data))
        
        self.step.genStep("remove the overlay")
        self.report.be.checkbox(ui_name=self.bt_name,section=self.report.be.icon(attr=self.report.el['icon app_remove']).xpath,num=2).set(True)
        
        self.remove_data =[['Remove'+' ' +self.bt_name]] 
        self.mv_report = self.report.tb.data(columns=self.report.el['table over_ch'])
        
        self.step.genInfo('Exp remove_data: %s, mv report: %s.' % (self.remove_data, self.mv_report))
        assert_true(assertRecordsEqual(self.remove_data,self.mv_report))
        
        self.report.be.button(ui_name=self.report.el['button apply'],section=self.report.be.icon(attr=self.report.el['icon app_remove'])).click(1)
        self.report.be.button(ui_name=self.report.el['button apply'],section=self.report.be.icon(attr=self.report.el['icon sub_app'],ignore_hidden=True).xpath).click(1)
                
        self.ch_data = self.report.tb.data(columns=self.report.el['table over_pre'])
        assert_true([self.bt_name] not in self.ch_data)
        
        com_data = []
        last_data = self.gmsrest.getApplyOverlays()
        self.step.genInfo('Exp data: %s' % list(last_data.values())[0])
        
        assert_equal(list(last_data.values())[0],com_data)
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

