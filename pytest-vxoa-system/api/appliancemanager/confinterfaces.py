from api.appliancemanager.appliancemgmt import ApplianceMgmt
import logging
logger=logging.getLogger(__name__)

class ConfInterfaces(ApplianceMgmt):
    def __init__(self):
        super(ConfInterfaces, self).__init__(["Configuration", "Interfaces"])
        self.el = self.be.el['vxoa_conf_interfaces']
        self.htb = self.tb(table=self.be.icon(attr=self.el['icon hardware']).xpath,index=self.el['table name'])
        self.dtb = self.tb(self.be.icon(attr=self.el['icon dynamic']).xpath,index=self.el['table name'])
    
    def parseInterfacesRest(self, rest_dict):
        """
        Return: lists of Interfaces entries
        """
        results = [[],[]]
        status = {True: "up", False: "down"}
        for entry in rest_dict['ifInfo']:
            name = entry['ifname']
            oper = status[entry['oper']]
            ip = "%s/%s" % (entry['ipv4'], entry['ipv4mask'])
            if ip == "/": ip = ""
            mtu = str(entry['mtu'])
            if name in rest_dict['macIfs']:
                admin = status[entry['admin']]
                public_ip = entry['publicIp']
                conf_s_d = "%s / %s" % (entry['ifSpeed'],entry['ifDuplex'])
                stat_s = list(filter(str.isdigit, str(entry['speed'])))
                stat_s_d = "%s / %s" % (stat_s,entry['duplex'].split()[0]) if stat_s else ''
                mac = entry['mac']
                results[0].append([name, admin, oper, ip, public_ip, conf_s_d, stat_s_d, mtu, mac])
            else:
                results[1].append([name, oper, ip, mtu])
        logger.info("Interfaces Rest Data: %s" % results)
        return results
