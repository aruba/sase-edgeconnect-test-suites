import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_show_dynamic_policies
]
class TestNatPolicyTabAdvancedShowDynamicPolicies(unittest.TestCase):
    """
    sel-1333:Verify the checkbox 'Show Dynamic Policies' can work well
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginAp().login())
        self.report = NatpolicyTabGms(False)
        self.saas = SaasOptAp()

    def test_natPolicyTabAdvancedShowDynamicPolicies(self):
        self.app1 = ApMgmGlobals.getAppliance()
        self.curr_ip = self.app1['mgmt_addr']
        self.curr_name = self.app1['name']
        self.step.genStep("go to Configurate-Saas Optimization in Appliance,Enabled the checkbox about 'Enabled Saasoptimization',and then click the button 'Apply'")
        self.saas.be.checkbox(ui_name = self.saas.el['checkbox def_enable_saas_opt']).set(True)
        self.saas.be.button(ui_name = self.saas.el['button def_apply']).click()
        self.saas.waitWaitingDialogInvisiable()

        self.step.genStep("select one data in saas optimization, disabled the 'optimize and 'Advertise', click the button 'Apply''")
        self.saas.tb.set(row=1, value={self.saas.el['table hdr_optimize']: True,self.saas.el['table hdr_advertise']: True})
        self.saas.be.button(ui_name = self.saas.el['button def_apply']).click()
        self.saas.waitWaitingDialogInvisiable()

        LogoutAp().logout()

        self.step.genStep("Go to gms-nat policies, select the checkbox 'Show Dynamic Policies',Verify the dynamic policies data will be showed")
        assert_true(LoginGms().login())
        tree = DynaTreeGms()
        tree.select(self.report.be.el['gms_tree']['link tree_root'])
        gms_menu = MenuGms()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])

        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        self.report.be.button(ui_name=self.report.el['button def_advanced']).click(5)
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
        self.report.be.icon(attr=self.report.el['icon show_dyn_policies']).click()

        self.step.genStep('Verify the GMS UI report data is consistent with the rest data.')
        self.ui_data = self.report.tb.data(columns = [self.report.el['table edit']], included=False)
        app1_nat_dyn_rest = getGmsRestSession(GmsRestURL.NAT_MAP_DYNAMIC_NEID %self.curr_nepk)
        self.step.genInfo('app1_nat_dyn_rest====%s.'%app1_nat_dyn_rest)

        rest_data = self.report.parseDbDynamic(self.curr_name,app1_nat_dyn_rest)
        self.step.genInfo('rest_data====%s.'%rest_data)
        for i in rest_data:
            assert_true(i in self.ui_data)

        self.step.genStep("Go to gms-nat policies, disabled the checkbox 'Show Dynamic Policies',Verify the dynamic policies data will not be showed")
        self.report.be.icon(attr=self.report.el['icon show_dyn_policies']).click(5)
        self.ui_data = self.report.tb.data(columns = [self.report.el['table edit']], included=False)
        for i in rest_data:
            assert_true(i not in self.ui_data)


    def tearDown(self):
        try:
            self.spsession = ApplianceSession(self.app1)
            self.spsession.execute("saas disable")
            self.spsession.close()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

