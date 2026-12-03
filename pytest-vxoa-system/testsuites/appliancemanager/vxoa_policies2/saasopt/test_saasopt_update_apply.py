import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_update_apply
]
class TestSaaSOptUpdateApply(unittest.TestCase):
    """
    Verify settings can be updated, applied
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def test_saasopt_update_apply(self):
        saasopt = self.saasopt
        self.step.genStep('Verify user can enable/disable SaaS Optimization')
        saasopt_status = saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).value
        self.step.genInfo('Current saas opt status: %s' % saasopt_status)
        assert_equal(saasopt_status, bool(saasopt.tb.data()))
        global_msg = saasopt.be.icon(attr=saasopt.be.el['common_element']['icon global_msg'])
        for s in [not saasopt_status, saasopt_status]:
            saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).set(s)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
            assert_true(saasopt.be.wait(20).until(saasopt.be.ec.text_to_be_present_in_element(
                        global_msg.xpath, saasopt.el['text successful_msg'])))
            saasopt.waitWaitingDialogInvisiable()
            assert_equal(s, bool(saasopt.tb.data()))

        self.step.genStep('Verify user can change RTT Calculation Interval')
        rtt_calc_int_range = saasopt.getRttCalcIntRange()
        new_rtt_calc_int = random.randint(rtt_calc_int_range[0],rtt_calc_int_range[1])
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).set(new_rtt_calc_int)
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
        assert_true(saasopt.be.wait(20).until(saasopt.be.ec.text_to_be_present_in_element(
                    global_msg.xpath, saasopt.el['text successful_msg'])))
        saasopt.waitWaitingDialogInvisiable()
        assert_equal(new_rtt_calc_int, int(saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).value))
        assert_equal(new_rtt_calc_int, saasopt.parseCloudApplicationsConfRest()['rtt_interval'])

        self.step.genStep('Verify user can change application settings')
        if not saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).value:
            saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).set(True)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
            assert_true(saasopt.be.wait(20).until(saasopt.be.ec.text_to_be_present_in_element(
                        global_msg.xpath, saasopt.el['text successful_msg'])))
            saasopt.waitWaitingDialogInvisiable()
            time.sleep(5)

        self.step.genStep('Select 3 app randomly')
        exp_rows = []
        apps = saasopt.tb.data()
        rows = random.sample(list(range(len(apps))), 3)
        rtts = random.sample(list(range(1,1000, 10)), 3)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_search']).set(apps[rows[0]][0])
        i = saasopt.tb.data(columns=saasopt.el['table hdr_appname']).index([apps[rows[0]][0]]) + 1
        saasopt.tb.set(row = i, value={'Optimize':True, 'Advertise':True, 'RTT Threshold':rtts[0]})
        exp_rows.append([apps[rows[0]][0], True, True, rtts[0], apps[rows[0]][4], apps[rows[0]][5]])
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_search']).set(apps[rows[1]][0])
        i = saasopt.tb.data(columns=saasopt.el['table hdr_appname']).index([apps[rows[1]][0]]) +1
        saasopt.tb.set(row = i, value={'Optimize':True, 'Advertise':False, 'RTT Threshold':rtts[1]})
        exp_rows.append([apps[rows[1]][0], True, False, rtts[1], apps[rows[1]][4], apps[rows[1]][5]])
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_search']).set(apps[rows[2]][0])
        i = saasopt.tb.data(columns=saasopt.el['table hdr_appname']).index([apps[rows[2]][0]]) + 1
        saasopt.tb.set(row = i, value={'Optimize':False, 'Advertise':True, 'RTT Threshold':rtts[2]})
        exp_rows.append([apps[rows[2]][0], False, True, rtts[2], apps[rows[2]][4], apps[rows[2]][5]])
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
        assert_true(saasopt.be.wait(20).until(saasopt.be.ec.text_to_be_present_in_element(                                                                                          
                    global_msg.xpath, saasopt.el['text successful_msg'])))
        saasopt.waitWaitingDialogInvisiable()
        time.sleep(5)
        Sel().refresh()
        time.sleep(5)
        act_apps = saasopt.tb.data()
        act_rows = [act_apps[x] for x in rows]
        self.step.genInfo('compare with UI results')
        ui_exp_rows = copy.deepcopy(exp_rows)
        for r in ui_exp_rows:
            r[3] = str(r[3]) + ' ms'
        assert_equal(ui_exp_rows, act_rows)

        self.step.genInfo('comare with REST data')
        rest_exp_rows = copy.deepcopy(exp_rows)
        for r in rest_exp_rows:
            if r[4]:
                r[4] = sorted(r[4].split(', ')) if ', ' in r[4] else [r[4]]
            else:
                r[4] = []
        rest_rows = [saasopt.parseCloudApplicationsConfRest()['apps'][x] for x in rows]
        assert_equal(selColumns(rest_exp_rows,[0,1,2,3]), selColumns(rest_rows,[0,1,2,3]))

        self.step.genStep('Verify entries in Monitroing -> SaaS Optimization')
        mon_saas = MonSaasopt()
        mon_raws = mon_saas.tb.data(columns = [mon_saas.el['table app_name'],
                                               mon_saas.el['table rtt_threshold'],
                                               mon_saas.el['table domain']])
        assertRecordsEqual(mon_raws, selColumns(exp_rows, [0,3,4]))


    def tearDown(self):
        try:
            self.saasopt.menu.select()
            self.saasopt.be.checkbox(ui_name = self.saasopt.el['checkbox def_enable_saas_opt']).set(False)
            self.saasopt.be.button(ui_name = self.saasopt.el['button def_apply']).click()
            self.saasopt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

