import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_edit_apply
]
class TestAuthenticationReportTabEditApply(GmsEditApplyTemp, unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Authentication and Authorization report works well.
    author: llei
    """

    def init(self):
        self.report = AuthTab()
        self.report.vel = self.report.be.el['vxoa_admin_auth']

    def config(self):
        self.content_section = self.report.be.icon(attr=self.report.vel['section auth_content']).xpath
        self.radius_section = self.report.be.icon(attr=self.report.vel['section radius']).xpath
        self.tacacs_section = self.report.be.icon(attr=self.report.vel['section tacacs']).xpath

        self.report.vtb1 = self.report.tb(table=self.radius_section)
        self.report.vtb2 = self.report.tb(table=self.tacacs_section)

        self.first = self.report.be.select(ui_name=self.report.vel['select def_auth_order_first'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.second = self.report.be.select(ui_name=self.report.vel['select def_auth_order_second'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.third = self.report.be.select(ui_name=self.report.vel['select def_auth_order_third'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.map_order = self.report.be.select(ui_name=self.report.vel['select def_auth_info_map_order'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.def_user = self.report.be.select(ui_name=self.report.vel['select def_auth_info_def_user'], ignore_hidden=True, axes='following-sibling', section=self.content_section)

        first = random.choice(self.first.options)
        if first == 'RADIUS Server':
            first_gms = 'radius'
        elif first == 'TACACS+ Server':
            first_gms = 'tacacs+'
        elif first == 'Local':
            first_gms = 'local'
        else:
            first_gms = ''

        second = 'Local'
        third = random.choice(self.third.options)
        if third == 'RADIUS Server':
            third_gms = 'radius'
        elif third == 'TACACS+ Server':
            third_gms = 'tacacs+'
        elif third == 'Local':
            third_gms = 'local'
        else:
            third_gms = ''
        map_order = random.choice(self.map_order.options)
        if map_order == 'Local Only':
            map_order_gms = 'local-only'
        elif map_order == 'Remote First':
            map_order_gms = 'remote-first'
        else:
            map_order_gms = 'remote-only'


        def_user = random.choice(self.def_user.options)
        self.first.set(first)
        self.second.set(second)
        self.third.set(third)
        self.map_order.set(map_order)
        self.def_user.set(def_user)

        self.report.be.button(ui_name=self.report.vel['button def_radius_server_add'],
                              section=self.radius_section).click()
        self.report.vtb1.set(
            value={self.report.vel['table tacacs_server_server']: (lab_credentials.get('ip_3022')),
                   self.report.vel['table tacacs_server_port']: '8888', self.report.vel['table tacacs_server_key']: '2',
                   self.report.vel['table tacacs_server_timeout']: '2',
                   self.report.vel['table tacacs_server_retries']: '2',
                   self.report.vel['table tacacs_server_enabled']: False})

        self.report.be.button(ui_name=self.report.vel['button def_tacacs_server_add'],
                              section=self.tacacs_section).click()
        self.report.vtb2.set(
            value={self.report.vel['table tacacs_server_server']: (lab_credentials.get('ip_3022')),
                   self.report.vel['table tacacs_server_port']: '8888', self.report.vel['table tacacs_server_type']: '',
                   self.report.vel['table tacacs_server_key']: '2', self.report.vel['table tacacs_server_timeout']: '2',
                   self.report.vel['table tacacs_server_retries']: '2',
                   self.report.vel['table tacacs_server_enabled']: False})

        self.conf_settings = [self.app_name, first_gms, str(second).lower(), str(third_gms).lower(),map_order_gms,def_user]
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb1.delete()
        self.report.vtb2.delete()

        self.first = self.report.be.select(ui_name=self.report.vel['select def_auth_order_first'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.second = self.report.be.select(ui_name=self.report.vel['select def_auth_order_second'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.third = self.report.be.select(ui_name=self.report.vel['select def_auth_order_third'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.map_order = self.report.be.select(ui_name=self.report.vel['select def_auth_info_map_order'], ignore_hidden=True, axes='following-sibling', section=self.content_section)
        self.def_user = self.report.be.select(ui_name=self.report.vel['select def_auth_info_def_user'], ignore_hidden=True, axes='following-sibling', section=self.content_section)

        first = 'Local'
        second = 'None'
        third = 'None'
        map_order = 'Remote First'
        def_user = 'admin'
        self.first.set(first)
        self.second.set(second)
        self.third.set(third)
        self.map_order.set(map_order)
        self.def_user.set(def_user)

        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_AuthenticationReportTabEditApply(self):
        self.gmsEditApplyTemp()
