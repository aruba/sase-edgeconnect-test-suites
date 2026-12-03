"""
#Import templates of test case
from templates.gms.report_default_view_temp import ReportDefaultViewTemp
from templates.gms.report_search_temp import ReportSearchTemp
from templates.gms.report_selecting_appliances_temp import ReportSelAppliancesTemp
from templates.gms.report_template_link_temp import ReportTemplateLinkTemp
from templates.gms.report_export_temp import ReportExportTemp
from templates.gms.report_refresh_temp import ReportRefreshTemp

from templates.vxoa.vxoa_default_view_temp import VxoaDefaultViewTemp
from templates.vxoa.vxoa_table_add_edit_del_temp import VxoaTableAddEditDelTemp
from templates.vxoa.vxoa_table_search_temp import VxoaTableSearchTemp
from templates.vxoa.vxoa_add_edit_del_shaper_with_diff_mode_temp import VxoaAddEditDelShaperWithDiffModeTemp
from templates.vxoa.vxoa_monitor_user_temp import VxoaMonitorUserTemp
from templates.vxoa.vxoa_sw_upgrade_temp import VxoaSWUpgradeTemp
"""
from api.common.utils import auto_find_module

for mod, c in auto_find_module('templates/*/*.py'):
    exec('from {} import {}'.format(mod, c))
