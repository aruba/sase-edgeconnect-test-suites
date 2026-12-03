import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsaasoptmization,
    pytest.mark.test_template_groups_saasopt_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupssaasoptApplysetting(unittest.TestCase):
    """
    Verify apply template in gms-template -saas-optimization can work fine
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.report = SaasoptimizationTab()
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        
        
    def test_TemplateGroupssaasoptapplysetting(self):
        self.tree.select(self.tree.el['link tree_root'])
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_saasoptimation"].items()))
        self.tgname = genRandomChar('alphabet', 8)
        
        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_saas_optimization"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_saas_optimization"])
        
        self.sec = self.tg.be.icon(attr=self.els["icon temp_cont"]).xpath
        self.tg.be.checkbox(ui_name=self.els['checkbox def_enable_saas_opt'],section=self.sec).set(True)
        
        self.app_name = 'Adobe'
        self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set(self.app_name)
        neg_value = {self.els['table hdr_optimize']:True}
        self.tg.tb.set(row=1,value=neg_value)
        self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set('\ue007')

        self.tg.applyTemp(self.tg.activeTemplate())

        self.step.genStep("Get data that user defined by REST URL")
        self.expect_data =self.tg.tb.data()
        
        self.step.genInfo('The expect data are %s' % self.expect_data)
        for data in self.expect_data:
            data[3] = data[3].split()[0]
            appdata = sorted(str(data[4]).split(', '),key=str.lower)
            data[4] = "".join(appdata)
        
        rest_user_data = applianceGet(self.report.rest, other_app='no')
        real_user_apps = []
        for app in list(rest_user_data['application'].keys()):
            real_user_apps.append([rest_user_data['application'][app]['app_name'],
                            rest_user_data['application'][app]['client_enabled'],
                            rest_user_data['application'][app]['enabled'],
                            str(rest_user_data['application'][app]['rtt_threshold']),
                            ", ".join(sorted(rest_user_data['application'][app]['domain'].values()))])
        
        for data in real_user_apps:
            data[3] = str(data[3])
            midata = sorted(str(data[4]).split(', '),key=str.lower)
            data[4] = "".join(midata)
        
        self.step.genInfo('Rest URL data: %s' % real_user_apps)
        
        self.step.genStep("Verify the data are right.")
        assert_true(assertRecordsEqual(real_user_apps, self.expect_data))
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            self.tg.applyTemp(self.els["link tn_saas_optimization"])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
