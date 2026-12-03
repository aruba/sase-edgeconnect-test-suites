import pytest
from api.common.apmgm_dependency import *
import session

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyOprCli
]
class TestOptPolicyOprCli(unittest.TestCase):
    """
    Verify map and rule can be added from cli.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_optPolicyOprCli(self):
        self.step.genStep('Create a map and add a rule through cli.')
        opt = self.opt = Optimization()
        optel = self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        opt.be.button(ui_name=optel['button add_rule']).click(1)
        rule_pri = str(random.randint(10000, 65534))
        opt.tb.set(value={'Priority': rule_pri})
        map_name = self.map_name = self.map_name = genRandomChar('alphabet', 8)
        proto = 'udp'
        vlan = 'lan0.234'
        cmd1 = 'opt-map '+map_name+' '+rule_pri+' match protocol '+proto+' any any dscp any vlan '+vlan
        cmd2 = 'opt-map '+map_name+' '+rule_pri+' set tcp disable'
        sp1_sess = self.sp1_sess = ApplianceSession(ApMgmGlobals().getAppliance())
        sp1_sess.execute(cmd1)
        sp1_sess.execute(cmd2)
                
        self.step.genStep('Verify map %s is added.' % map_name)
        Sel().refresh()
        sel_map = opt.be.select(ui_name=optel['select select_map'])
        assert_true(map_name in sel_map.options)
        
        self.step.genStep('Verify the new rule is showed correctly in the new map.')
        sel_map.set(map_name)
        mc = 'Protocol ' + proto + ',  Interface ' + vlan
        rule_data = [rule_pri, mc, 'balanced', True, True, False, '', 'none', '']
        assert_true(rule_data in opt.tb.data([optel['table hdr_comment']], False))
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the map.')
            self.opt.be.select(ui_name=self.optel['select select_map']).set(self.map_name)
            self.opt.delMap()
            self.opt.be.button(ui_name=self.optel['button apply']).click()
            self.opt.waitWaitingDialogInvisiable()
            self.step.genStep('Close the session.')
            self.sp1_sess.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
