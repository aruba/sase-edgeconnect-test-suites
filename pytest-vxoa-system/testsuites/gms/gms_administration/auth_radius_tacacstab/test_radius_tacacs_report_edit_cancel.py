import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_edit_cancel
]
class TestRadiusTacacsReportTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in RADIUS and TACACS report works well.
    author: yizhang
    """

    def init(self):
        self.report = AuthTab(False)
        self.report.vel = self.report.be.el['vxoa_admin_auth']

    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click()

    def extra(self):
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

    def config(self):
        self.first.set(random.choice(self.first.options))
        self.second.set('Local')
        self.third.set(random.choice(self.third.options))
        self.map_order.set(random.choice(self.map_order.options))
        self.def_user.set(random.choice(self.def_user.options))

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

    def getSettings(self):
        settings = []

        settings.append(self.first.value)
        settings.append(self.second.value)
        settings.append(self.third.value)
        settings.append(self.map_order.value)
        settings.append(self.def_user.value)
        settings.append(self.report.vtb1.data())
        settings.append(self.report.vtb2.data())

        return settings

    def test_RadiusTacacsReportTabEditCancel(self):
        self.gmsEditCancelTemp()