import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnetflow,
    pytest.mark.TestTGNetFlowValidation
]
class TestTGNetFlowValidation(unittest.TestCase):
    """
    Validation for Active Flow Timeout, Traffic Type, IP Address and Port
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def __verifyBtnIconStat(self, status):
        time.sleep(3)
        self.step.genInfo("Verify buttons status")
        assert_equal(self.tg.be.button(ui_name=self.tgels['button save']).is_enabled(), status[0])
        assert_equal(self.tg.be.button(ui_name=self.tgels['button saveas']).is_enabled(), status[1])
        assert_equal(self.tg.be.button(ui_name=self.tgels['button cancel']).is_enabled(), status[2])
        assert_equal(self.tg.be.button(ui_name=self.tgels['button apply_templates']).is_enabled(), status[3])
        assert_equal(self.tg.be.button(ui_name=self.els['button add'], section=self.els['text def_collectors']).is_enabled(), status[4])
    
    @property
    def __fee(self):
        return self.tg.be.checkbox(ui_name=self.els['checkbox flow_exp_en'], ignore_hidden=True)
    @property
    def __aft(self):
        return self.tg.be.inputbox(ui_name=self.els['inputbox active_flow_timeout'], ignore_hidden=True)
    @property
    def __tt1(self):
        return self.tg.be.checkbox(ui_name=self.els['checkbox wan_tx'], num=1, ignore_hidden=True)
    @property
    def __tt2(self):
        return self.tg.be.checkbox(ui_name=self.els['checkbox wan_rx'], num=2, ignore_hidden=True)
    @property
    def __tt3(self):
        return self.tg.be.checkbox(ui_name=self.els['checkbox lan_tx'], num=3, ignore_hidden=True)
    @property
    def __tt4(self):
        return self.tg.be.checkbox(ui_name=self.els['checkbox lan_rx'], num=4, ignore_hidden=True)
    @property
    def __add(self):
        return self.tg.be.button(ui_name=self.els['button add'], ignore_hidden=True)
    @property
    def __save(self):
        return self.tg.be.button(ui_name=self.tgels['button save'], ignore_hidden=True)
    @property
    def __cancel(self):
        return self.tg.be.button(ui_name=self.tgels['button cancel'], ignore_hidden=True)
        
    def test_TGNetFlowValidation(self):
        self.els = self.tg.be.el['gms_template_netflow']
        name = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group '%s'" % name)
        self.tgels = self.tg.be.el['gms_templates']
        self.tg.addTempGroup(name)
        self.step.genStep("Switch to '%s' template" % self.tgels["link tn_netflow"])
        self.tg.switchTemplate(self.tgels["link tn_netflow"])
        self.tg.selectTemplates([self.tgels["link tn_netflow"]])
        
        self.step.genStep('Get current configuration')
        orig_config = []
        orig_collector = self.tg.tb.data()
        for item in [self.__fee, self.__aft, self.__tt1, self.__tt2, self.__tt3, self.__tt4]:
            orig_config.append(item.value)
        
        self.step.genStep('Set invalid "active flow timeout"')
        invalid_aft = ['0', '31', '\ue003', genRandomChar(length=1)]
        valid_aft = str(random.randint(0,30))
        self.__fee.set(True)
        for val in invalid_aft:
            self.step.genStep('Set value "%s"' % val)
            self.__aft.set(val + '\ue007')
            self.__verifyBtnIconStat([False, False, True, False, True])
            self.step.genStep('Error "%s" is displayed' % self.els['text invalid_timeout'])
            assert_true(self.tg.be.text(ui_name=self.els['text invalid_timeout']).is_displayed())
            self.__aft.set(valid_aft + '\ue007')
            assert_false(self.tg.be.icon(attr=self.els['icon global_msg']).is_displayed())
        
        self.step.genStep('Click Cancel')
        self.__cancel.click(3)
        
        self.step.genStep('The setting can be restored back.')
        for i,item in enumerate([self.__fee, self.__aft, self.__tt1, self.__tt2, self.__tt3, self.__tt4]):
            assert_equal(item.value, orig_config[i])
        
        self.step.genStep('Deselect all Traffic Types')
        self.__fee.set(True)
        for item in [self.__tt1, self.__tt2, self.__tt3, self.__tt4]:
            item.set(False)
        
        self.step.genStep('Verify error "%s" is displayed' % self.els['text invalid_traffic_type'])
        self.__verifyBtnIconStat([False, False, True, False, True])
        assert_true(self.tg.be.text(ui_name=self.els['text invalid_traffic_type']).is_displayed())
        
        self.step.genStep('Click Cancel')
        self.__cancel.click(3)
        
        self.step.genStep('The setting can be restored back.')
        for i,item in enumerate([self.__fee, self.__aft, self.__tt1, self.__tt2, self.__tt3, self.__tt4]):
            assert_equal(item.value, orig_config[i])
            
        self.step.genStep('Add a collector.')
        self.__fee.set(True)
        self.__add.click()
        
        self.step.genStep('Set invalid ip.')
        invalid_ip = []
        valid_ip = genIpAddr()[0]
        invalid_ip.append(["1.1.1", self.els['text invalid_ip']])
        invalid_ip.append([genRandomChar(), self.els['text invalid_ip']])
        invalid_ip.append(['\ue003', self.els['text invalid_ip']])
        invalid_ip.append(["127.%s.%s.%s" %(random.randint(0,255), random.randint(0,255), random.randint(0,255)), self.els['text loopback_ip']])
        invalid_ip.append(["%s.%s.%s.%s" %(random.randint(224, 239), random.randint(0,255), random.randint(0,255), random.randint(0,255)), self.els['text multicast_ip']])
        
        for val in invalid_ip:
            self.step.genStep('Set value "%s"' % val[0])
            self.tg.tb.set(row=1, value={self.els['table ip']:val[0]})
            self.__verifyBtnIconStat([False, False, True, False, False])
            self.step.genStep('Error "%s" is displayed' % val[1])
            assert_true(self.tg.be.text(ui_name=val[1]).is_displayed())
            self.tg.tb.set(row=1, value={self.els['table ip']:valid_ip})
            assert_false(self.tg.be.icon(attr=self.els['icon global_msg']).is_displayed())
        
        self.step.genStep('Set invalid port.')
        invalid_port = ['\ue003', genRandomChar(), 0, 65536]
        valid_port = random.randint(1, 65535)
        
        for val in invalid_port:
            self.step.genStep('Set value "%s"' % val)
            self.tg.tb.set(row=1, value={self.els['table port']:val})
            self.__verifyBtnIconStat([False, False, True, False, False])
            self.step.genStep('Error "%s" is displayed' % self.els['text invalid_port'])
            assert_true(self.tg.be.text(ui_name=self.els['text invalid_port']).is_displayed())
            self.tg.tb.set(row=1, value={self.els['table port']:valid_port})
            assert_false(self.tg.be.icon(attr=self.els['icon global_msg']).is_displayed())
        
        self.step.genStep('Set a duplicate IP Address and Port combination for it.')
        self.__add.click()
        self.tg.tb.set(value={self.els['table ip']:valid_ip, self.els['table port']:valid_port})
        self.__verifyBtnIconStat([False, False, True, False, False])
        self.step.genStep('Error "%s" is displayed' % self.els['text dup_ip_port'])
        assert_true(self.tg.be.text(ui_name=self.els['text dup_ip_port']).is_displayed())
        
        self.step.genStep('Click Cancel')
        self.__cancel.click(3)
        
        self.step.genStep('The setting can be restored back.')
        assert_false(self.tg.tb.data())
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
