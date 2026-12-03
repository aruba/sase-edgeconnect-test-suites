import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_add_mod_del
]
class TestLoopBackAddModDel(unittest.TestCase):
    """
    VXOA-49400: [VXOA-Configuration-Loopback] Verify the add, modify and delete function in the Loopback page works well
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfLoopback()
        self.common_el = self.page.be.el['common_element']

    def add(self):
        self.step.genStep("Add two firewall zones by rest api and wait for 1 minute")
        self.page.addFirewallZoneByRest(count=2)
        time.sleep(60)

        self.page.be.button(ui_name=self.page.el["button refresh"]).click(1)
        self.page.waitWaitingDialogInvisiable(120)
        self.page.tb.delete()
        # for lo in ['1', '2', '3', '4']:
        for lo in ['1']:
            self.step.genStep("Click Add button")
            self.page.be.button(ui_name=self.page.el["button def_add"], section=self.page.el["text title"]).click()

            self.step.genStep("Configure the interface")
            interface_sec = self.page.be.icon(attr=self.page.el["icon lookback_interface_dialog"]).xpath
            self.page.be.inputbox(ui_name=self.page.el["inputbox sub_lo"], seciton=interface_sec).set(lo)
            # IP input
            self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=3).set('%s.%s.%s.%s' % (lo, lo, lo, lo))
            # Mask input
            self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=4).set(lo)

            self.page.be.icon(attr=self.page.el['icon btn_add']).click()

        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.page.el["text title"]).click(1)
        self.page.waitWaitingDialogInvisiable(120)
        time.sleep(30)
        self.verify()

    def modify(self):
        # for lo in ['1', '2', '3', '4']:
        for lo in ['1']:
            self.page.tb.select(row='lo%s' % lo, column=self.page.el['table edit'], click=3)
            ip = str(int(lo) * 11)
            mask = str(int(lo) + 1)
            # IP input
            self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=3).set('%s.%s.%s.%s' % (ip, ip, ip, ip))
            # Mask input
            self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=4).set(mask)
            # Admin
            admin = self.page.be.select(ui_name=self.page.el["select sub_admin"]).options
            admin.remove(self.page.be.select(ui_name=self.page.el["select sub_admin"]).value)
            self.page.be.select(ui_name=self.page.el["select sub_admin"]).set(random.choice(admin))
            # Label
            label = self.page.be.select(attr=self.page.el["icon lookback_interface_dialog"], num=2).options
            label.remove(self.page.be.select(attr=self.page.el["icon lookback_interface_dialog"], num=2).value)
            self.page.be.select(attr=self.page.el["icon lookback_interface_dialog"], num=2).set(random.choice(label))
            # Zone
            zone = self.page.be.select(attr=self.page.el["icon lookback_interface_dialog"], num=3).options
            zone.remove(self.page.be.select(attr=self.page.el["icon lookback_interface_dialog"], num=3).value)
            self.page.be.select(attr=self.page.el["icon lookback_interface_dialog"], num=3).set(random.choice(zone))
            self.page.be.icon(attr=self.page.el['icon btn_add']).click()

        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.page.el["text title"]).click(1)
        self.page.waitWaitingDialogInvisiable(120)
        self.verify()

    def delete(self):
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.page.el["text title"]).click(1)
        self.page.waitWaitingDialogInvisiable(120)
        self.verify()

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        self.page.be.button(ui_name=self.page.el["button refresh"]).click(1)
        self.page.waitWaitingDialogInvisiable(120)
        self.ap_rst = self.page.parseRest(applianceGet(self.page.rest, other_app='no'))
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table edit'], ''], included=False)
        self.step.genInfo('UI data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))

    def test_loop_back_add_mod_del(self):

        self.step.genStep("Add a new rule.")
        self.add()

        self.step.genStep("Modify the rule.")
        self.modify()

        self.step.genStep("Delete the rule.")
        self.delete()

    def tearDown(self):
        try:
            self.page.delAllZones()
            appliancePost(RestURL.LOOPBACK, {})
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()




