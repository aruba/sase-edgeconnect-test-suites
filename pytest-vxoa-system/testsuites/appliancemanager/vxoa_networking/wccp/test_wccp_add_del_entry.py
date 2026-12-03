import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awart,
    pytest.mark.TestWCCPAddDelEntry
]
class TestWCCPAddDelEntry(unittest.TestCase):
    """
    Verify that user is able to add an entry in Service Group List
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_WCCPAddDelEntry(self):
        self.wccp = wccp = WCCP()
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        next_hop = getSystemInfo(spsession)['Next Hop']
        
        self.step.genStep('Add an entry.')
        wccp.tb.delete()
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click(1)
        wccp.tb.set(value={wccp.el['table gid']: 51, wccp.el['table router_ip']: next_hop, wccp.el['table protocol']:'tcp'})
        
        self.step.genStep('Apply the changes.')
        wccp.be.button(ui_name=wccp.el['button def_apply']).click()
        wccp.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify apply message is displayed.')
        assert_true(wccp.be.text(ui_name=wccp.el['text apply_msg']).is_displayed())
        
        exp_table = wccp.tb.data(columns=[wccp.el['table opr_stat'], wccp.el['table adv_settings'], ''], included=False)[0]
        self.step.genStep('Verify changes are saved using CLI.')
        act_table = getWCCPInfo(spsession)[0]
        self.step.genInfo('Exp: %s, act: %s.' % (exp_table, act_table))
        assert_equal(exp_table, act_table)
        
        self.step.genStep('Delete the entry.')
        wccp.tb.delete()
        
        self.step.genStep('Apply the changes.')
        wccp.be.button(ui_name=wccp.el['button def_apply']).click()
        wccp.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify apply message is displayed.')
        assert_true(wccp.be.text(ui_name=wccp.el['text apply_msg']).is_displayed())
        
        self.step.genStep('Verify entry is deleted using CLI.')
        act_table = getWCCPInfo(spsession)[0]
        self.step.genInfo('act: %s.' % act_table)
        assert_false(act_table)
        
        self.step.genStep('Make changes to "%s".' % wccp.el['table adv_settings'])
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click(1)
        wccp.be.icon(attr=wccp.el['icon detail'], section=wccp.tb.select(column=wccp.el['table adv_settings'])['xpath']).click(2)
        exp_adv = [str(random.randint(0,100)), str(random.randint(0,255)), random.choice(wccp.be.select(ui_name=wccp.el['select sgd_assign_m']).options), random.choice(wccp.be.select(ui_name=wccp.el['select sgd_assign_d'], num=2).options)]
        wccp.be.inputbox(ui_name=wccp.el['inputbox sgd_weight'],section = wccp.el['section svr_grp_adv_settings'] ).set(exp_adv[0])
        wccp.be.inputbox(ui_name=wccp.el['inputbox sgd_priority'], num=2, section = wccp.el['section svr_grp_adv_settings']).set(exp_adv[1])
        wccp.be.select(ui_name=wccp.el['select sgd_assign_m'], section = wccp.el['section svr_grp_adv_settings']).set(exp_adv[2])
        wccp.be.select(ui_name=wccp.el['select sgd_assign_d'], num=2, section = wccp.el['section svr_grp_adv_settings']).set(exp_adv[3])
        wccp.be.button(ui_name=wccp.el['button ok'], section = wccp.el['section svr_grp_adv_settings']).click(1)
        wccp.be.button(ui_name=wccp.el['button def_apply']).click()
        wccp.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify changes are set correctly.')
        cli_data = getWCCPInfo(spsession)[1]
        spsession.close()
        act_adv = [cli_data['Weight'], cli_data['Priority'], cli_data['Assignment Method'], cli_data['Assignment Detail']]
        self.step.genInfo('Exp: %s, act: %s.' % (exp_adv, act_adv))
        assert_equal(exp_adv, act_adv)
        
    def tearDown(self):
        try:
            self.wccp.tb.delete()
            self.wccp.be.button(ui_name=self.wccp.el['button def_apply']).click()
            self.wccp.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
