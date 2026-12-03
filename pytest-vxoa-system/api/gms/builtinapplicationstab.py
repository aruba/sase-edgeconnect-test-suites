from .report import TabReport
from api.common.appliancerestsession import applianceGet,RestURL


class BuiltinApplicationstab(TabReport):
    def __init__(self):
        super(BuiltinApplicationstab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_builtin_app']]
        self.el = self.be.el['gms_built_in_applicatoins']
        self.tb(index=self.el['table name'])

    def parseRest(self, rest):
        results = []
        for name in list(rest.keys()):
            if isinstance(rest[name], str):
                results.append([name, ""])
            else:
                results.append([name, rest[name]['ports']])
        return results

