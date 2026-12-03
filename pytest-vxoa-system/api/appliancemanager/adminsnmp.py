from api.appliancemanager.appliancemgmt import ApplianceMgmt
import time

class AdminSNMP(ApplianceMgmt):
    def __init__(self):
        super(AdminSNMP, self).__init__(["Administration", "SNMP"])
        time.sleep(3)
        self.tb(index=self.be.el['vxoa_admin_snmp']['table tr_host'])
        
    def parseSNMPRest(self, rest_data):
        """
        Return the SNMP rest data as a dict
        """
        results = {}
        if rest_data["auto_launch"]:
            results["Enable SNMP"] = rest_data["auto_launch"]
            results["Enable SNMP Traps"] = rest_data["traps"]["enable"]
            results["Read-Only Community"] = rest_data["access"]["rocommunity"]
            results["Default Trap Community"] = rest_data["traps"]["trap_community"]
            results["SNMP V3"]=[]
            if "v3" in list(rest_data.keys()):
                for mal in list(rest_data["v3"]["users"].values()):
                    midata =[mal["enable"]]
                    midata.append(mal["self"])
                    if mal["hash_type"] == 'sha': midata.append("SHA1")
                    else: midata.append("MD5")
                    midata.append(mal["auth_key"])
                    if mal["privacy_type"] =='aes-128': midata.append("AES-128")
                    else: midata.append("DES")
                    midata.append(mal["privacy_key"])
                    results["SNMP V3"].append(midata)
            results["Trap Receivers"] = []
            if "trapsink" in list(rest_data.keys()):
                for val in list(rest_data["trapsink"]["sink"].values()):
                    entry = [val["self"]]
                    if val["type"] == 'trap-v1': entry.append("v1")
                    elif val["type"] =='trap-v3': entry.append("v3")
                    else: entry.append("v2c")
                    entry.append(val["community"])
                    entry.append(val["enable"])
                    results["Trap Receivers"].append(entry)
        else:
            results["Enable SNMP"] = rest_data["auto_launch"]
            results["Enable SNMP Traps"] = rest_data["traps"]["enable"]
            results["Default Trap Community"] = rest_data["traps"]["trap_community"]
        return results
