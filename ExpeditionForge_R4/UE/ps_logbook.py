"""One local itinerary. No account. Load and store only the visit just entered, never editor state."""
from sector import *
def run():
    p={}
    vars0(p,'Version Visit SelectedRoad Arc CompletedVisits','Journey',INT,0)
    vars0(p,'Pulled OffMain ReachedWindow WalkedOutside TookPhoto GotPassenger CameFromObservation InService RearDoor FadedOut IsIgnited ChartComplete','Journey',FLAG,False)
    vars0(p,'ParkingX ParkingY ParkingYaw ArcCorrection Spool WallSeconds','Journey')
    import b4_contract
    b4_contract.journal(p)
    b=setupbp(BOOK,u.SaveGame,p)
    defaults(b,p);save(b)
    return dict(path=b.get_path_name(),variables=list(p))

