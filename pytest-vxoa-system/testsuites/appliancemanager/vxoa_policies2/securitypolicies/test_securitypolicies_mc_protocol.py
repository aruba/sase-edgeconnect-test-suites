import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_mc_protocol
]
class TestSecuritypoliciesMcProtocol(VxoaPolicyMcSelectTemp, unittest.TestCase):
    """
    VXOA-45025: [VXOA-Configuration-Security Policies] Verify all operation about "Protocol" works well in window "Match Criteria".
    author: jlin
    """
    def init(self):
        self.page = ConfSecurityPolicies()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox protocol']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.def_val = 'ip'
        self.org_vals = ['Match Everything']
        self.rest_all_values = ['ip', 'tcp', 'udp', 'ah', 'egp', 'eigrp', 'encap', 'esp', 'etherip', 'fc', 'gre', 'icmp', 'idpr', 'idpr-cmtp', 'idrp', 'igmp', 'igp', 'ip-comp', 'ip-mobility', 'ipip', 'ipip4', 'ipx-in-ip', 'irtp', 'iso-ip', 'iso-tp4', 'l2tp', 'mhrp', 'ospf', 'pim', 'rdp', 'rsvp', 'sctp', 'tlsp', 'vrrp', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24', '25', '26', '27', '28', '29', '30', '31', '32', '33', '34', '35', '36', '37', '38', '39', '40', '41', '42', '43', '44', '45', '46', '47', '48', '49', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '63', '64', '65', '66', '67', '68', '69', '70', '71', '72', '73', '74', '75', '76', '77', '78', '79', '80', '81', '82', '83', '84', '85', '86', '87', '88', '89', '90', '91', '92', '93', '94', '95', '96', '97', '98', '99', '100', '101', '102', '103', '104', '105', '106', '107', '108', '109', '110', '111', '112', '113', '114', '115', '116', '117', '118', '119', '120', '121', '122', '123', '124', '125', '126', '127', '128', '129', '130', '131', '132', '133', '134', '135', '136', '137', '138', '139', '140', '141', '142', '143', '144', '145', '146', '147', '148', '149', '150', '151', '152', '153', '154', '155', '156', '157', '158', '159', '160', '161', '162', '163', '164', '165', '166', '167', '168', '169', '170', '171', '172', '173', '174', '175', '176', '177', '178', '179', '180', '181', '182', '183', '184', '185', '186', '187', '188', '189', '190', '191', '192', '193', '194', '195', '196', '197', '198', '199', '200', '201', '202', '203', '204', '205', '206', '207', '208', '209', '210', '211', '212', '213', '214', '215', '216', '217', '218', '219', '220', '221', '222', '223', '224', '225', '226', '227', '228', '229', '230', '231', '232', '233', '234', '235', '236', '237', '238', '239', '240', '241', '242', '243', '244', '245', '246', '247', '248', '249', '250', '251', '252', '253', '254', '255']
        self.sel_vals = [random.choice(self.rest_all_values), random.choice(self.rest_all_values), random.choice(self.rest_all_values)]

    def before(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

    def verifyForSave(self, pri, sum_str):
        self.step.genStep('Verify summary text is right.')
        sum_str = self.els['text def_mc_val1'] if sum_str.endswith('any') else sum_str
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
        self.page.tb.set(value={self.els['table cmn_pri']: pri})  # bug VXOA-46223
        tb_dt = [x for x in self.page.tb.data([self.els['table cmn_pri'], self.els['table cmn_match_criteria']]) if x[0] == pri]
        assert_equal(sum_str, tb_dt[0][1])

        self.step.genStep('Click apply button and verify successful message is showed.')
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.page.waitWaitingDialogInvisiable()
        self.page.tb.set(row=pri, value={self.els['table cmn_pri']: pri})  # bug

        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin()
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc(pri)
        sum_str_lst = sorted(re.split(r',\s*', sum_str))
        rest_mc_lst = sorted(re.split(r',\s*', self.rest_mc))
        assert_equal(sum_str_lst, rest_mc_lst)

    def getRestMc(self, pri):
        rest_data = self.page.parseRest(applianceGet(self.page.rest)['map1'])
        chk_dt = [x for x in rest_data if x[2] == pri]
        self.rest_mc = chk_dt[0][3]

    def test_securitypolicies_mc_protocol(self):
        self.vxoaPolicyMcSelectTemp()

    def tearDown(self):
        try:
            self.step.genStep('Delete all policies.')
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


