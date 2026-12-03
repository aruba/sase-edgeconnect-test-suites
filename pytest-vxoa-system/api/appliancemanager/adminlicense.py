from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL

class AdminLicense(ApplianceMgmt):
    def __init__(self):
        super(AdminLicense, self).__init__(["Administration", "License & Registration"])
        self.el = self.be.el['vxoa_admin_license']
    
    def parseLicenseRest(self, other_app='no'):
        """
        Return the License rest data as a list
        """
        rest_data = applianceGet(RestURL.LICENSE, other_app)
        result = []
        result.append(rest_data['licenseKey'])
        result.append(rest_data['startDate'])
        result.append(rest_data['endDate'] if rest_data['endDate'] else 'None')
        result.append(rest_data['serial'].replace('-','').upper())
        result.append(rest_data['display'])
        return result
