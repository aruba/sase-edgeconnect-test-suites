import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_add_edit_del_ipv6
]
class TestRoutePolicyAddEditDelIpv6(VxoaTableAddEditDelTemp,unittest.TestCase):
    """
    Verify the settings of Route Policy can be added/edited/deleted ipv6 entry.
    author: wchen
    """
    def init(self):
        self.page = Route()
        self.entry_val_orig = [{self.page.el['table hdr_prio']: '100', 
                                self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0084') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0171') + '/64')},
                               {self.page.el['table hdr_prio']: '200',
                                self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0182') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0188') + '/64')},
                               {self.page.el['table hdr_prio']: '300',
                                self.page.el['table hdr_match_criteria']: 'Match Everything'}]
        self.entry_val_edit = [{self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0212') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0215') + '/64')},
                               {self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0216') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0217') + '/64')},
                               {self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0218') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0219') + '/64')}]
    
    def getRest(self):
        self.tb_rst = self.page.parseRouteRest(applianceGet(self.page.rest, other_app='no'))['map1']
    
    def test_RoutePolicyAddEditDelIpv6(self):
        self.vxoaTableAddEditDelTemp()

    
