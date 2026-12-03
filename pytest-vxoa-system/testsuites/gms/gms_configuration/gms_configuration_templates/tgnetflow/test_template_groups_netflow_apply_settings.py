import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnetflow,
    pytest.mark.TestTGNetFlowApplySettings,
    pytest.mark.sanity_test
]
class TestTGNetFlowApplySettings(unittest.TestCase):
    """
    Verify function of applying NetFlow settings to appliances
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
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
        
    def __verifyWithRestURL(self, exp_values, exp_collector, other_app='no'):
        self.step.genStep('Compare the template settings with that read from appliance, they should be equal')
        rest_data = self.tg.parseNetFlowRest(other_app)
        self.step.genInfo('Rest data: %s' % rest_data)
        assert_equal(exp_values[0], rest_data['Flow Exporting Enabled'])
        assert_equal(exp_values[1], rest_data['Active Flow Timeout'])
        assert_equal(exp_values[2], rest_data['WAN Tx'])
        assert_equal(exp_values[3], rest_data['WAN Rx'])
        assert_equal(exp_values[4], rest_data['LAN Tx'])
        assert_equal(exp_values[5], rest_data['LAN Rx'])
        assert_true(assertRecordsEqual(exp_collector, rest_data['Collectors']))
    
    def test_TGNetFlowApplySettings(self):
        self.els = self.tg.be.el['gms_template_netflow']
        name = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group '%s'" % name)
        self.tgels = self.tg.be.el['gms_templates']
        self.tg.addTempGroup(name)
        self.step.genStep("Switch to '%s' template" % self.tgels["link tn_netflow"])
        self.tg.switchTemplate(self.tgels["link tn_netflow"])
        
        self.step.genStep('Get current configuration')
        orig_config = []
        orig_collector = self.tg.tb.data([self.els['table ip'], self.els['table port']])
        for item in [self.__fee, self.__aft, self.__tt1, self.__tt2, self.__tt3, self.__tt4]:
            orig_config.append(item.value)
        
        self.step.genStep('Modify settings in NetFlow Configuration and Collectors')
        exp_config = [True, str(random.randint(1,30)), not self.__tt1.value, not self.__tt2.value, not self.__tt3.value, not self.__tt4.value]
        for i,item in enumerate([self.__fee, self.__aft, self.__tt1, self.__tt2, self.__tt3, self.__tt4]):
            item.set(exp_config[i])
        exp_collector = [[genIpAddr()[0], str(random.randint(1, 65535))]]
        self.__add.click()
        self.tg.tb.set(value={self.els['table ip']:exp_collector[0][0], self.els['table port']:exp_collector[0][1]})
        
        self.step.genStep('Select one appliance and enable the checkbox of NetFlow template')
        self.tree = DynaTree()
        this_app = ApMgmGlobals().getAppliance()
        other_app = ApMgmGlobals().getOtherAppliance()
        self.tree.select(this_app['mgmt_addr']+" ("+this_app['name'].upper()+")")
        self.tg.applyTemp(self.tgels["link tn_netflow"])
        self.__verifyWithRestURL(exp_config, exp_collector)
        
        self.step.genStep('Select both appliances and apply the template')
        self.tree.select(other_app['mgmt_addr']+" ("+other_app['name'].upper()+")")
        self.tg.applyTemp(self.tgels["link tn_netflow"])
        self.__verifyWithRestURL(exp_config, exp_collector, 'yes')
        
        self.step.genStep('Restore the settings in NetFlow Configuration and Collectors')
        for i,item in enumerate([self.__aft, self.__tt1, self.__tt2, self.__tt3, self.__tt4]):
            item.set(orig_config[i+1])
        self.tg.tb.delete()
        self.__fee.set(orig_config[0])
        
        self.step.genStep('Apply the default settings to both appliances')
        self.tg.applyTemp(self.tgels["link tn_netflow"])
        self.__verifyWithRestURL(orig_config, orig_collector)
        self.__verifyWithRestURL(orig_config, orig_collector, 'yes')
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
