"""Create a small, synthetic sample dataset for smoke-testing (not the 200-doc experiment)."""
import pandas as pd
samples=[
("sample01","A local library launched a digital literacy programme on Tuesday. The programme will offer free weekly workshops on online safety, email skills and basic computer use. Sessions will run for eight weeks and will be open to adults and teenagers aged 16 and above. Registration is available at the library desk. Organisers said the pilot is funded by a community grant. No participant data will be published."),
("sample02","A university engineering department announced a student research showcase scheduled for 18 December. Twenty teams will present projects covering robotics, renewable energy, software and accessibility. Judges from local industry will evaluate the demonstrations. The department expects about 300 visitors. Entry is free, but visitors must register online before attending."),
("sample03","The municipal water authority said maintenance work will take place in two neighbourhoods on Thursday from 9 am to 4 pm. Residents may experience reduced pressure during the work. Officials advised households to store drinking water in advance. The authority stated that normal service should resume after maintenance, subject to progress."),
]
pd.DataFrame(samples,columns=['id','text']).to_csv('data/sample_documents.csv',index=False)
print('Wrote data/sample_documents.csv')
