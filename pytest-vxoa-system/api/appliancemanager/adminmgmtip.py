from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import logging

class AdminMgmtip(ApplianceMgmt):
    def __init__(self):
        super(AdminMgmtip, self).__init__(["Administration", "Hostname/IP"])
        self.el = self.be.el['vxoa_admin_managementip']
        self.tb(index=self.el['table name'])

    def parseMgmtipRest(self, other_app='no'):
        """
        Return the management ip/hostname rest data as a list
        """
        results = []
        rest_data = applianceGet(RestURL.MANAGE_INTERFACE,other_app)
        results.append(rest_data["hostname"])                
        results.append(["mgmt0",rest_data["mgmt0"]["ipv4"]["dhcp"],rest_data["mgmt0"]["ipv4"]["ip"]+"/"+str(rest_data["mgmt0"]["ipv4"]["mask"]), rest_data["mgmt0"]["ipv4"]["defaultGateway"]])
        results.append(["mgmt1",rest_data["mgmt1"]["ipv4"]["dhcp"],rest_data["mgmt1"]["ipv4"]["ip"]+"/"+str(rest_data["mgmt1"]["ipv4"]["mask"]), rest_data["mgmt1"]["ipv4"]["defaultGateway"]])
        return results
