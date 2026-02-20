"""
Django Management Command: load_stem_questions

Loads unique STEM questions into the database.

Usage:
    python manage.py load_stem_questions
"""

from django.core.management.base import BaseCommand
from learning.models import Question, Option, Topic, DifficultyLevel


class Command(BaseCommand):
    help = 'Load unique STEM questions into the database'

    def handle(self, *args, **options):
        # Get topics and difficulties
        try:
            science = Topic.objects.get(name='Science')
            mathematics = Topic.objects.get(name='Mathematics')
            technology = Topic.objects.get(name='Technology')
            engineering = Topic.objects.get(name='Engineering')
            
            easy = DifficultyLevel.objects.get(name='Easy')
            medium = DifficultyLevel.objects.get(name='Medium')
            hard = DifficultyLevel.objects.get(name='Hard')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))
            self.stdout.write('Make sure topics and difficulties exist in the database.')
            return

        # Questions: (question_text, option_a, option_b, option_c, option_d, correct_answer)
        # correct_answer is 'A', 'B', 'C', or 'D'
        
        questions_data = [
            # =====================================================================
            # SCIENCE - Easy - 7-9
            # =====================================================================
            (science, easy, "7-9", "What do plants need to make food?", "Sunlight", "Darkness", "Cold", "Noise", "A"),
            (science, easy, "7-9", "How many legs does a cat have?", "2", "4", "6", "8", "B"),
            (science, easy, "7-9", "What is the color of grass?", "Blue", "Red", "Green", "Yellow", "C"),
            (science, easy, "7-9", "Where does the sun rise?", "West", "North", "South", "East", "D"),
            (science, easy, "7-9", "What do fish use to breathe?", "Gills", "Lungs", "Nose", "Skin", "A"),
            (science, easy, "7-9", "What animal says 'moo'?", "Dog", "Cow", "Cat", "Bird", "B"),
            (science, easy, "7-9", "How many days are in a week?", "5", "6", "7", "8", "C"),
            (science, easy, "7-9", "What falls from clouds when it rains?", "Snow", "Sand", "Leaves", "Water", "D"),
            (science, easy, "7-9", "What is ice made of?", "Water", "Air", "Milk", "Juice", "A"),
            (science, easy, "7-9", "Which body part do we use to smell?", "Ears", "Nose", "Hands", "Feet", "B"),
            
            # SCIENCE - Medium - 7-9
            (science, medium, "7-9", "What planet do we live on?", "Earth", "Mars", "Venus", "Jupiter", "A"),
            (science, medium, "7-9", "What gas do we breathe in?", "Carbon dioxide", "Oxygen", "Nitrogen", "Helium", "B"),
            (science, medium, "7-9", "How many seasons are there in a year?", "2", "3", "4", "5", "C"),
            (science, medium, "7-9", "What is the largest ocean?", "Atlantic", "Indian", "Arctic", "Pacific", "D"),
            (science, medium, "7-9", "What do caterpillars turn into?", "Butterflies", "Spiders", "Ants", "Bees", "A"),
            (science, medium, "7-9", "Which planet is closest to the Sun?", "Earth", "Mercury", "Mars", "Venus", "B"),
            (science, medium, "7-9", "What do roots do for a plant?", "Make food", "Attract bees", "Absorb water", "Seeds", "C"),
            (science, medium, "7-9", "What is the hardest part of your body?", "Skin", "Muscles", "Hair", "Teeth", "D"),
            (science, medium, "7-9", "What causes day and night?", "Earth's rotation", "Moon", "Sun moving", "Stars", "A"),
            (science, medium, "7-9", "Where do polar bears live?", "Desert", "Arctic", "Jungle", "Ocean", "B"),
            
            # SCIENCE - Hard - 7-9
            (science, hard, "7-9", "What process do plants use to make food?", "Photosynthesis", "Respiration", "Digestion", "Absorption", "A"),
            (science, hard, "7-9", "What type of animal is a frog?", "Mammal", "Amphibian", "Reptile", "Fish", "B"),
            (science, hard, "7-9", "What are clouds made of?", "Smoke", "Dust", "Water droplets", "Air", "C"),
            (science, hard, "7-9", "Which organ pumps blood?", "Brain", "Lungs", "Stomach", "Heart", "D"),
            (science, hard, "7-9", "What keeps us on the ground?", "Magnetism", "Gravity", "Friction", "Pressure", "B"),
            (science, hard, "7-9", "What is the center of our solar system?", "Earth", "Moon", "Mars", "Sun", "D"),
            (science, hard, "7-9", "What do herbivores eat?", "Plants", "Meat", "Both", "Nothing", "A"),
            (science, hard, "7-9", "What is evaporation?", "Water freezing", "Water to gas", "Water falling", "Water flowing", "B"),
            (science, hard, "7-9", "How do seeds travel?", "Walk", "Swim", "Wind or animals", "Stay still", "C"),
            (science, hard, "7-9", "What is the water cycle?", "Water movement in nature", "Waves", "River", "Rain only", "A"),
            
            # =====================================================================
            # SCIENCE - Easy - 10-12
            # =====================================================================
            (science, easy, "10-12", "What is H2O commonly known as?", "Water", "Salt", "Sugar", "Air", "A"),
            (science, easy, "10-12", "Which planet is the Red Planet?", "Venus", "Mars", "Jupiter", "Saturn", "B"),
            (science, easy, "10-12", "What is the largest human organ?", "Heart", "Brain", "Skin", "Liver", "C"),
            (science, easy, "10-12", "What gas do plants release?", "CO2", "Nitrogen", "Hydrogen", "Oxygen", "D"),
            (science, easy, "10-12", "What rock forms from lava?", "Igneous", "Sedimentary", "Metamorphic", "ite", "A"),
            (science, easy, "10-12", "How many bones does an adult have?", "150", "206", "300", "100", "B"),
            (science, easy, "10-12", "What is water's boiling point (°C)?", "50", "75", "100", "150", "C"),
            (science, easy, "10-12", "Which state has definite shape?", "Gas", "Liquid", "Plasma", "Solid", "D"),
            (science, easy, "10-12", "What is gold's chemical symbol?", "Au", "Ag", "Fe", "Cu", "A"),
            (science, easy, "10-12", "What Earth layer do we live on?", "Core", "Crust", "Mantle", "Magma", "B"),
            
            # SCIENCE - Medium - 10-12
            (science, medium, "10-12", "What do white blood cells do?", "Fight infections", "Carry oxygen", "Clot blood", "Digest", "A"),
            (science, medium, "10-12", "Which planet has most moons?", "Mars", "Saturn", "Jupiter", "Neptune", "B"),
            (science, medium, "10-12", "What is the smallest unit of life?", "Atom", "Molecule", "Cell", "Organ", "C"),
            (science, medium, "10-12", "What causes ocean tides?", "Wind", "Fish", "Earthquakes", "Moon's gravity", "D"),
            (science, medium, "10-12", "What is the lungs' main function?", "Gas exchange", "Pump blood", "Digest", "Filter", "A"),
            (science, medium, "10-12", "What vitamin comes from sunlight?", "A", "D", "C", "B", "B"),
            (science, medium, "10-12", "What is liquid becoming gas?", "Freezing", "Condensation", "Evaporation", "Melting", "C"),
            (science, medium, "10-12", "What plant part does photosynthesis?", "Roots", "Stem", "Flowers", "Leaves", "D"),
            (science, medium, "10-12", "What is iron's periodic symbol?", "Fe", "Ir", "In", "I", "A"),
            (science, medium, "10-12", "How long is Earth's orbit?", "24 hours", "365 days", "30 days", "7 days", "B"),
            
            # SCIENCE - Hard - 10-12
            (science, hard, "10-12", "What is the cell's powerhouse?", "Mitochondria", "Nucleus", "Ribosome", "Chloroplast", "A"),
            (science, hard, "10-12", "What is pure water's pH?", "5", "7", "9", "14", "B"),
            (science, hard, "10-12", "What type of wave is sound?", "Transverse", "EM", "Longitudinal", "Light", "C"),
            (science, hard, "10-12", "How do you calculate speed?", "Mass×Accel", "Force÷Area", "Work÷Time", "Distance÷Time", "D"),
            (science, hard, "10-12", "What is carbon's atomic number?", "6", "8", "12", "14", "A"),
            (science, hard, "10-12", "What does chlorophyll do?", "Store water", "Absorb light", "Transport", "Protect", "B"),
            (science, hard, "10-12", "What vessel carries blood from heart?", "Veins", "Capillaries", "Arteries", "Lymph", "C"),
            (science, hard, "10-12", "What is electrical resistance unit?", "Volt", "Ampere", "Watt", "Ohm", "D"),
            (science, hard, "10-12", "What is table salt's formula?", "NaCl", "KCl", "CaCl2", "MgCl2", "A"),
            (science, hard, "10-12", "What organelle has genetic info?", "Mitochondria", "Nucleus", "Ribosome", "Golgi", "B"),
            
            # =====================================================================
            # SCIENCE - Easy - 13-15
            # =====================================================================
            (science, easy, "13-15", "What is Newton's first law about?", "Inertia", "Acceleration", "Reaction", "Gravity", "A"),
            (science, easy, "13-15", "What is sodium's chemical symbol?", "So", "Na", "Sd", "N", "B"),
            (science, easy, "13-15", "What energy type is in food?", "Kinetic", "Nuclear", "Chemical", "Electrical", "C"),
            (science, easy, "13-15", "What is the SI unit of force?", "Joule", "Watt", "Pascal", "Newton", "D"),
            (science, easy, "13-15", "What is light's speed (approx)?", "300,000 km/s", "150,000", "500,000", "100,000", "A"),
            (science, easy, "13-15", "How do cells divide?", "Osmosis", "Mitosis", "Diffusion", "Fusion", "B"),
            (science, easy, "13-15", "What has negative charge in atom?", "Proton", "Neutron", "Electron", "Nucleus", "C"),
            (science, easy, "13-15", "What is study of living things?", "Chemistry", "Physics", "Geology", "Biology", "D"),
            (science, easy, "13-15", "What reaction releases energy?", "Exothermic", "Endothermic", "Neutral", "Isothermic", "A"),
            (science, easy, "13-15", "What is the largest planet?", "Saturn", "Jupiter", "Neptune", "Uranus", "B"),
            
            # SCIENCE - Medium - 13-15
            (science, medium, "13-15", "What is Earth's gravity acceleration?", "8.9 m/s²", "9.8 m/s²", "10.8 m/s²", "7.8 m/s²", "B"),
            (science, medium, "13-15", "What bond shares electrons?", "Ionic", "Metallic", "Covalent", "Hydrogen", "C"),
            (science, medium, "13-15", "What does DNA store?", "Energy", "Structure", "Proteins", "Genetic info", "D"),
            (science, medium, "13-15", "What is energy conservation law?", "Energy can't be created/destroyed", "Newton's law", "Ohm's law", "Boyle's law", "A"),
            (science, medium, "13-15", "What is frequency's unit?", "Meter", "Hertz", "Joule", "Newton", "B"),
            (science, medium, "13-15", "What is hydrogen's atomic mass?", "0", "0.5", "1", "2", "C"),
            (science, medium, "13-15", "What lens corrects nearsightedness?", "Convex", "Bifocal", "Cylindrical", "Concave", "D"),
            (science, medium, "13-15", "What is glucose's formula?", "C6H12O6", "C12H22O11", "CH4", "C2H6O", "A"),
            (science, medium, "13-15", "What do ribosomes make?", "Energy", "Proteins", "Divide cells", "Remove waste", "B"),
            (science, medium, "13-15", "What is photosynthesis formula?", "6CO2+6H2O→C6H12O6+6O2", "Reverse", "Different", "None", "A"),
            
            # SCIENCE - Hard - 13-15
            (science, hard, "13-15", "What is Avogadro's number?", "6.022×10²³", "3.14×10⁸", "1.6×10⁻¹⁹", "9.8×10⁶", "A"),
            (science, hard, "13-15", "What does E=mc² show?", "Energy", "Mass-energy equivalence", "Speed", "Force", "B"),
            (science, hard, "13-15", "What does Golgi apparatus do?", "Energy", "Proteins", "Modify/package proteins", "Division", "C"),
            (science, hard, "13-15", "What principle is MRI based on?", "X-rays", "Ultrasound", "Radioactive", "Nuclear magnetic resonance", "D"),
            (science, hard, "13-15", "What is Henderson-Hasselbalch for?", "pH calculations", "Speed", "Energy", "Mass", "A"),
            (science, hard, "13-15", "What is critical angle for?", "Reflection", "Total internal reflection", "Refraction", "Diffraction", "B"),
            (science, hard, "13-15", "What is oxygen's electron config?", "1s²2s²2p⁶", "1s²2s²2p³", "1s²2s²2p⁴", "1s²2s¹2p⁵", "C"),
            (science, hard, "13-15", "What does ATP synthase make?", "DNA", "Proteins", "Glucose", "ATP", "D"),
            (science, hard, "13-15", "What is Krebs cycle also called?", "Citric acid cycle", "Glycolysis", "Electron transport", "Fermentation", "A"),
            (science, hard, "13-15", "What determines chemical properties?", "Neutrons", "Electrons", "Protons", "Mass", "B"),
            
            # =====================================================================
            # MATHEMATICS - Easy - 7-9
            # =====================================================================
            (mathematics, easy, "7-9", "What is 5 + 3?", "8", "7", "9", "6", "A"),
            (mathematics, easy, "7-9", "What is 10 - 4?", "5", "6", "7", "8", "B"),
            (mathematics, easy, "7-9", "How many sides does a triangle have?", "2", "4", "3", "5", "C"),
            (mathematics, easy, "7-9", "What is 2 × 3?", "5", "7", "8", "6", "D"),
            (mathematics, easy, "7-9", "What is 12 ÷ 4?", "3", "4", "2", "5", "A"),
            (mathematics, easy, "7-9", "What comes after 15?", "14", "16", "17", "13", "B"),
            (mathematics, easy, "7-9", "What is 7 + 8?", "14", "16", "15", "13", "C"),
            (mathematics, easy, "7-9", "How many corners does a square have?", "3", "5", "6", "4", "D"),
            (mathematics, easy, "7-9", "What is 20 - 7?", "13", "14", "12", "11", "A"),
            (mathematics, easy, "7-9", "What is 4 × 5?", "18", "20", "22", "25", "B"),
            
            # MATHEMATICS - Medium - 7-9
            (mathematics, medium, "7-9", "What is 25 + 37?", "62", "52", "72", "57", "A"),
            (mathematics, medium, "7-9", "What is 100 - 45?", "45", "55", "65", "50", "B"),
            (mathematics, medium, "7-9", "What is 6 × 7?", "40", "48", "42", "36", "C"),
            (mathematics, medium, "7-9", "What is 56 ÷ 8?", "6", "8", "9", "7", "D"),
            (mathematics, medium, "7-9", "What is half of 24?", "12", "14", "10", "11", "A"),
            (mathematics, medium, "7-9", "How many minutes in an hour?", "30", "60", "45", "90", "B"),
            (mathematics, medium, "7-9", "What is 9 × 9?", "72", "90", "81", "99", "C"),
            (mathematics, medium, "7-9", "What is 144 ÷ 12?", "11", "14", "10", "12", "D"),
            (mathematics, medium, "7-9", "What is 3 × 8 + 2?", "26", "28", "22", "24", "A"),
            (mathematics, medium, "7-9", "Perimeter of square with side 5?", "15", "20", "25", "10", "B"),
            
            # MATHEMATICS - Hard - 7-9
            (mathematics, hard, "7-9", "What is 234 + 567?", "801", "791", "811", "781", "A"),
            (mathematics, hard, "7-9", "What is 1000 - 378?", "612", "622", "632", "642", "B"),
            (mathematics, hard, "7-9", "What is 15 × 12?", "170", "190", "180", "160", "C"),
            (mathematics, hard, "7-9", "What is 225 ÷ 15?", "12", "18", "20", "15", "D"),
            (mathematics, hard, "7-9", "Area of rectangle 6 × 8?", "48", "56", "42", "54", "A"),
            (mathematics, hard, "7-9", "What fraction equals 0.5?", "1/4", "1/2", "1/3", "2/3", "B"),
            (mathematics, hard, "7-9", "What is 7²?", "42", "56", "49", "64", "C"),
            (mathematics, hard, "7-9", "Next: 2, 4, 8, 16, ?", "20", "24", "28", "32", "D"),
            (mathematics, hard, "7-9", "What is 25% of 80?", "20", "25", "15", "30", "A"),
            (mathematics, hard, "7-9", "How many edges does a cube have?", "6", "12", "8", "10", "B"),
            
            # =====================================================================
            # MATHEMATICS - Easy - 10-12
            # =====================================================================
            (mathematics, easy, "10-12", "What is √64?", "8", "6", "7", "9", "A"),
            (mathematics, easy, "10-12", "What is 15% of 200?", "25", "30", "35", "40", "B"),
            (mathematics, easy, "10-12", "What is π approximately?", "2.14", "4.14", "3.14", "5.14", "C"),
            (mathematics, easy, "10-12", "What is -5 + 12?", "17", "-7", "-17", "7", "D"),
            (mathematics, easy, "10-12", "What is 2³?", "8", "6", "9", "12", "A"),
            (mathematics, easy, "10-12", "What is LCM of 4 and 6?", "2", "12", "24", "6", "B"),
            (mathematics, easy, "10-12", "Solve: x + 5 = 12", "5", "6", "7", "8", "C"),
            (mathematics, easy, "10-12", "What is 3/4 as decimal?", "0.25", "0.5", "0.34", "0.75", "D"),
            (mathematics, easy, "10-12", "What is GCD of 12 and 18?", "6", "3", "9", "12", "A"),
            (mathematics, easy, "10-12", "Circle area, radius 7? (π=22/7)", "144", "154", "164", "174", "B"),
            
            # MATHEMATICS - Medium - 10-12
            (mathematics, medium, "10-12", "Solve: 2x + 3 = 11", "4", "3", "5", "6", "A"),
            (mathematics, medium, "10-12", "Slope of y = 3x + 2?", "2", "3", "5", "1", "B"),
            (mathematics, medium, "10-12", "What is 5!?", "25", "60", "120", "720", "C"),
            (mathematics, medium, "10-12", "Sum of angles in triangle?", "90°", "270°", "360°", "180°", "D"),
            (mathematics, medium, "10-12", "Simplify: 3x + 2x - x", "4x", "5x", "6x", "3x", "A"),
            (mathematics, medium, "10-12", "Median of 2, 5, 7, 9, 11?", "5", "7", "9", "6", "B"),
            (mathematics, medium, "10-12", "What is 2⁴ × 2²?", "32", "16", "64", "128", "C"),
            (mathematics, medium, "10-12", "Circumference, diameter 14?", "22", "33", "55", "44", "D"),
            (mathematics, medium, "10-12", "Solve: x² = 49", "±7", "7", "-7", "49", "A"),
            (mathematics, medium, "10-12", "Mode of 2, 3, 3, 4, 5, 3?", "2", "3", "4", "5", "B"),
            
            # MATHEMATICS - Hard - 10-12
            (mathematics, hard, "10-12", "Factorize: x² - 9", "(x+3)(x-3)", "(x+9)(x-1)", "(x+3)²", "(x-3)²", "A"),
            (mathematics, hard, "10-12", "Discriminant of x² + 4x + 4?", "-16", "0", "16", "8", "B"),
            (mathematics, hard, "10-12", "Solve: |x - 3| = 5", "8,2", "-2,8", "-8,-2", "8 or -2", "D"),
            (mathematics, hard, "10-12", "What is log₁₀(1000)?", "3", "2", "4", "10", "A"),
            (mathematics, hard, "10-12", "Sum of first 10 natural numbers?", "45", "55", "50", "60", "B"),
            (mathematics, hard, "10-12", "Line through (0,0) with slope 2?", "y=x", "y=2", "y=2x", "x=2y", "C"),
            (mathematics, hard, "10-12", "What is sin(30°)?", "1", "√3/2", "1/√2", "1/2", "D"),
            (mathematics, hard, "10-12", "Simplify: (a²b³)²", "a⁴b⁶", "a⁴b⁵", "a²b⁶", "a³b⁶", "A"),
            (mathematics, hard, "10-12", "10th term AP: 2, 5, 8, 11...?", "26", "29", "32", "35", "B"),
            (mathematics, hard, "10-12", "Probability of heads in coin toss?", "0", "1", "0.5", "0.25", "C"),
            
            # =====================================================================
            # MATHEMATICS - Easy - 13-15
            # =====================================================================
            (mathematics, easy, "13-15", "What is the quadratic formula?", "(-b±√(b²-4ac))/2a", "-b/2a", "√(b²-4ac)", "b²-4ac", "A"),
            (mathematics, easy, "13-15", "What is sin²θ + cos²θ?", "0", "1", "2", "sinθ", "B"),
            (mathematics, easy, "13-15", "What is derivative of x²?", "x", "2", "2x", "x²", "C"),
            (mathematics, easy, "13-15", "What is integral of 2x?", "2", "x", "2x", "x²", "D"),
            (mathematics, easy, "13-15", "What is tan(45°)?", "1", "0", "√2", "1/√2", "A"),
            (mathematics, easy, "13-15", "What is the distance formula?", "|x₂-x₁|", "√[(x₂-x₁)²+(y₂-y₁)²]", "(x₂-x₁)+(y₂-y₁)", "(x₂-x₁)(y₂-y₁)", "B"),
            (mathematics, easy, "13-15", "What is i² (imaginary unit)?", "1", "i", "-1", "-i", "C"),
            (mathematics, easy, "13-15", "Interior angles of hexagon?", "360°", "540°", "180°", "720°", "D"),
            (mathematics, easy, "13-15", "What is log(ab)?", "log a + log b", "log a - log b", "log a × log b", "log a/log b", "A"),
            (mathematics, easy, "13-15", "Period of sin(x)?", "π", "2π", "π/2", "4π", "B"),
            
            # MATHEMATICS - Medium - 13-15
            (mathematics, medium, "13-15", "Derivative of sin(x)?", "cos(x)", "-cos(x)", "sin(x)", "-sin(x)", "A"),
            (mathematics, medium, "13-15", "Solve: x² - 5x + 6 = 0", "1,6", "2,3", "3,4", "-2,-3", "B"),
            (mathematics, medium, "13-15", "Integral of cos(x)?", "-cos(x)", "-sin(x)", "sin(x)", "tan(x)", "C"),
            (mathematics, medium, "13-15", "Expand (a+b)²", "a²+b²", "a²-2ab+b²", "2a²+2b²", "a²+2ab+b²", "D"),
            (mathematics, medium, "13-15", "lim(x→0) sin(x)/x?", "1", "0", "∞", "undefined", "A"),
            (mathematics, medium, "13-15", "Circle equation center (0,0) radius r?", "x+y=r", "x²+y²=r²", "x²-y²=r²", "xy=r²", "B"),
            (mathematics, medium, "13-15", "Dot product of perpendicular vectors?", "1", "Maximum", "0", "Undefined", "C"),
            (mathematics, medium, "13-15", "d/dx(eˣ)?", "xeˣ⁻¹", "eˣ⁻¹", "xeˣ", "eˣ", "D"),
            (mathematics, medium, "13-15", "∫eˣdx?", "eˣ+C", "xeˣ+C", "eˣ⁺¹+C", "ln(x)+C", "A"),
            (mathematics, medium, "13-15", "Cross product of parallel vectors?", "Maximum", "0", "1", "Undefined", "B"),
            
            # MATHEMATICS - Hard - 13-15
            (mathematics, hard, "13-15", "Taylor series of eˣ at x=0?", "Σ(xⁿ/n!)", "Σ(xⁿ)", "Σ(n!xⁿ)", "Σ(x/n)", "A"),
            (mathematics, hard, "13-15", "Laplace transform of 1?", "s", "1/s", "1", "s²", "B"),
            (mathematics, hard, "13-15", "Determinant of [[a,b],[c,d]]?", "ac-bd", "ab-cd", "ad-bc", "ad+bc", "C"),
            (mathematics, hard, "13-15", "Eigenvalue equation?", "Av=v", "Av=λ", "Av=0", "Av=λv", "D"),
            (mathematics, hard, "13-15", "∫(1/x)dx?", "ln|x|+C", "x⁻¹+C", "1+C", "-1/x²+C", "A"),
            (mathematics, hard, "13-15", "Maclaurin series is Taylor at?", "x=1", "x=0", "x=∞", "x=-1", "B"),
            (mathematics, hard, "13-15", "Divergence of vector field F?", "∇×F", "∇F", "∇·F", "F·∇", "C"),
            (mathematics, hard, "13-15", "Green's theorem relates?", "Volume", "Surface", "Points", "Line and double integrals", "D"),
            (mathematics, hard, "13-15", "Fourier transform converts?", "Time to frequency", "Differentiation", "Integration", "Matrices", "A"),
            (mathematics, hard, "13-15", "Rank of matrix is?", "Rows", "Independent rows/columns", "Determinant", "Trace", "B"),
            
            # =====================================================================
            # TECHNOLOGY - Easy - 7-9
            # =====================================================================
            (technology, easy, "7-9", "What device do you type with?", "Keyboard", "Mouse", "Monitor", "Speaker", "A"),
            (technology, easy, "7-9", "What do you click with?", "Keyboard", "Mouse", "Screen", "CPU", "B"),
            (technology, easy, "7-9", "Where do you see computer content?", "Keyboard", "Mouse", "Monitor", "CPU", "C"),
            (technology, easy, "7-9", "What plays computer sound?", "Monitor", "Mouse", "Keyboard", "Speaker", "D"),
            (technology, easy, "7-9", "What is the brain of a computer?", "CPU", "Monitor", "Mouse", "Keyboard", "A"),
            (technology, easy, "7-9", "What stores files?", "Monitor", "Hard drive", "Mouse", "Keyboard", "B"),
            (technology, easy, "7-9", "What connects to internet?", "Mouse", "Keyboard", "WiFi", "Monitor", "C"),
            (technology, easy, "7-9", "What prints documents?", "Monitor", "Mouse", "Keyboard", "Printer", "D"),
            (technology, easy, "7-9", "What is a tablet?", "Touchscreen computer", "Keyboard", "Mouse", "Printer", "A"),
            (technology, easy, "7-9", "What charges a laptop?", "Mouse", "Charger", "Keyboard", "Monitor", "B"),
            
            # TECHNOLOGY - Medium - 7-9
            (technology, medium, "7-9", "What does USB stand for?", "Universal Serial Bus", "United System", "User System", "Universal System", "A"),
            (technology, medium, "7-9", "What is software?", "Physical parts", "Programs and apps", "Cables", "Electricity", "B"),
            (technology, medium, "7-9", "What is hardware?", "Programs", "Apps", "Physical computer parts", "Internet", "C"),
            (technology, medium, "7-9", "What is the internet?", "Computer", "Software", "Hardware", "Network of computers", "D"),
            (technology, medium, "7-9", "What is a website?", "Page on internet", "Computer", "Hardware", "Cable", "A"),
            (technology, medium, "7-9", "What is a browser?", "Hardware", "Program to view websites", "Cable", "Printer", "B"),
            (technology, medium, "7-9", "What is downloading?", "Sending files", "Deleting", "Getting files from internet", "Creating", "C"),
            (technology, medium, "7-9", "What is uploading?", "Getting files", "Deleting", "Creating", "Sending files to internet", "D"),
            (technology, medium, "7-9", "What is an app?", "Application program", "Hardware", "Cable", "Website", "A"),
            (technology, medium, "7-9", "What is a password for?", "Speed", "Security", "Storage", "Display", "B"),
            
            # TECHNOLOGY - Hard - 7-9
            (technology, hard, "7-9", "What is coding?", "Writing computer instructions", "Drawing", "Typing", "Playing", "A"),
            (technology, hard, "7-9", "What is a computer virus?", "Helpful program", "Harmful program", "Hardware", "Website", "B"),
            (technology, hard, "7-9", "What is WiFi?", "Cable internet", "Wired", "Wireless internet", "Computer", "C"),
            (technology, hard, "7-9", "What does RAM stand for?", "Read Always Memory", "Run Access", "Read Any", "Random Access Memory", "D"),
            (technology, hard, "7-9", "What is the cloud?", "Online storage", "Weather", "Computer part", "Cable", "A"),
            (technology, hard, "7-9", "What is Bluetooth?", "Color", "Wireless technology", "Cable", "Website", "B"),
            (technology, hard, "7-9", "What file type is for pictures?", "DOC", "MP3", "JPG", "EXE", "C"),
            (technology, hard, "7-9", "What file type is for music?", "JPG", "DOC", "EXE", "MP3", "D"),
            (technology, hard, "7-9", "What is a search engine?", "Google, Bing", "Hardware", "Cable", "Printer", "A"),
            (technology, hard, "7-9", "What is copy and paste?", "Delete", "Duplicate content", "Print", "Save", "B"),
            
            # =====================================================================
            # TECHNOLOGY - Easy - 10-12
            # =====================================================================
            (technology, easy, "10-12", "What does CPU stand for?", "Central Processing Unit", "Computer Personal", "Central Program", "Computer Processing", "A"),
            (technology, easy, "10-12", "What is RAM used for?", "Permanent storage", "Temporary memory", "Display", "Sound", "B"),
            (technology, easy, "10-12", "What does HTML stand for?", "Hyper Text Markup Language", "High Tech Modern", "Hyper Transfer", "High Text", "A"),
            (technology, easy, "10-12", "What is an operating system?", "Hardware", "Software that manages computer", "Website", "Cable", "B"),
            (technology, easy, "10-12", "What is Google?", "Hardware", "Operating system", "Search engine", "Programming language", "C"),
            (technology, easy, "10-12", "What does www stand for?", "World Wide Web", "World Web Wide", "Wide World Web", "Web World Wide", "A"),
            (technology, easy, "10-12", "What is Microsoft Word for?", "Calculations", "Documents", "Pictures", "Music", "B"),
            (technology, easy, "10-12", "What is Excel for?", "Documents", "Pictures", "Spreadsheets", "Music", "C"),
            (technology, easy, "10-12", "What is a URL?", "Computer part", "Hardware", "Cable", "Website address", "D"),
            (technology, easy, "10-12", "What is email?", "Electronic mail", "Computer part", "Website", "Hardware", "A"),
            
            # TECHNOLOGY - Medium - 10-12
            (technology, medium, "10-12", "What language is for websites?", "JavaScript", "Python only", "Java only", "C++ only", "A"),
            (technology, medium, "10-12", "What is an IP address?", "Email", "Computer's network address", "Website", "Password", "B"),
            (technology, medium, "10-12", "What is a firewall?", "Physical wall", "Hardware", "Security system", "Cable", "C"),
            (technology, medium, "10-12", "What does PDF stand for?", "Personal Document", "Print Document", "Picture Data", "Portable Document Format", "D"),
            (technology, medium, "10-12", "What is binary code?", "Code using 0s and 1s", "Secret code", "Color code", "Number code", "A"),
            (technology, medium, "10-12", "What is a pixel?", "Sound unit", "Smallest screen element", "Memory unit", "Speed unit", "B"),
            (technology, medium, "10-12", "What is bandwidth?", "Music band", "Cable width", "Data transfer rate", "Screen size", "C"),
            (technology, medium, "10-12", "What is malware?", "Good software", "Hardware", "Cable", "Malicious software", "D"),
            (technology, medium, "10-12", "What is encryption?", "Coding data for security", "Deleting", "Copying", "Printing", "A"),
            (technology, medium, "10-12", "What is a gigabyte?", "Speed unit", "Storage unit (1 billion bytes)", "Display unit", "Sound unit", "B"),
            
            # TECHNOLOGY - Hard - 10-12
            (technology, hard, "10-12", "What is an algorithm?", "Step-by-step procedure", "Computer part", "Website", "Cable", "A"),
            (technology, hard, "10-12", "What is open source software?", "Paid", "Free, modifiable software", "Hardware", "Website", "B"),
            (technology, hard, "10-12", "What is a database?", "Hardware", "Website", "Organized data collection", "Cable", "C"),
            (technology, hard, "10-12", "What is cloud computing?", "Weather", "Local storage", "Hardware", "Internet-based computing", "D"),
            (technology, hard, "10-12", "What is machine learning?", "AI that learns from data", "Hardware", "Human learning", "Book learning", "A"),
            (technology, hard, "10-12", "What is a server?", "Client", "Computer that provides services", "Printer", "Monitor", "B"),
            (technology, hard, "10-12", "What is debugging?", "Adding bugs", "Creating", "Finding and fixing errors", "Deleting", "C"),
            (technology, hard, "10-12", "What is a router?", "Computer", "Printer", "Monitor", "Network traffic director", "D"),
            (technology, hard, "10-12", "What is VPN?", "Very Personal Network", "Virtual Private Network", "Video Processing", "Virtual Public", "B"),
            (technology, hard, "10-12", "What is API?", "Application Programming Interface", "Automatic Program", "Application Personal", "Automatic Personal", "A"),
            
            # =====================================================================
            # TECHNOLOGY - Easy - 13-15
            # =====================================================================
            (technology, easy, "13-15", "What does CSS stand for?", "Cascading Style Sheets", "Computer Style", "Creative Style", "Coded Style", "A"),
            (technology, easy, "13-15", "What is Python?", "Snake only", "Programming language", "Hardware", "Operating system", "B"),
            (technology, easy, "13-15", "What is Java?", "Coffee only", "Hardware", "Programming language", "Operating system", "C"),
            (technology, easy, "13-15", "What is an IDE?", "Integrated Development Environment", "Internet Data", "Internal Data", "Integrated Data", "A"),
            (technology, easy, "13-15", "What is GitHub?", "Gaming site", "Code hosting platform", "Social media", "Email service", "B"),
            (technology, easy, "13-15", "What is responsive design?", "Fast", "Slow", "Adapts to screen sizes", "Fixed", "C"),
            (technology, easy, "13-15", "What is SQL for?", "Web design", "Graphics", "Games", "Database queries", "D"),
            (technology, easy, "13-15", "What is a variable?", "Data container", "Function", "Loop", "Condition", "A"),
            (technology, easy, "13-15", "What is a function?", "Variable", "Reusable code block", "Loop", "Condition", "B"),
            (technology, easy, "13-15", "What is a loop?", "Variable", "Function", "Repeated code execution", "Condition", "C"),
            
            # TECHNOLOGY - Medium - 13-15
            (technology, medium, "13-15", "What is OOP?", "Programming with objects/classes", "Procedural", "Functional", "Assembly", "A"),
            (technology, medium, "13-15", "What is version control?", "Speed control", "Tracking code changes", "Volume control", "Display control", "B"),
            (technology, medium, "13-15", "What is a compiler?", "Translates to machine language", "Runs directly", "Edits", "Debugs", "A"),
            (technology, medium, "13-15", "What is recursion?", "Looping", "Function calling itself", "Variable assignment", "Condition", "B"),
            (technology, medium, "13-15", "What is inheritance in OOP?", "Money", "Class inheriting from another", "Variable copying", "Function calling", "B"),
            (technology, medium, "13-15", "What is polymorphism?", "One shape", "Many forms of method", "No forms", "Single form", "B"),
            (technology, medium, "13-15", "What is encapsulation?", "Opening data", "Hiding internal details", "Sharing all", "Deleting", "B"),
            (technology, medium, "13-15", "What is an array?", "Single value", "Collection of values", "Function", "Class", "B"),
            (technology, medium, "13-15", "What is a hash table?", "Key-value storage", "Array", "Loop", "Function", "A"),
            (technology, medium, "13-15", "What is an interpreter?", "Compiles all at once", "Runs code line by line", "Edits code", "Debugs code", "B"),
            
            # TECHNOLOGY - Hard - 13-15
            (technology, hard, "13-15", "What is Big O notation?", "Algorithm efficiency", "File size", "Screen size", "Memory", "A"),
            (technology, hard, "13-15", "What is a linked list?", "Array", "Nodes connected by pointers", "Hash table", "Tree", "B"),
            (technology, hard, "13-15", "What is a binary tree?", "Two trees", "Tree max 2 children per node", "Linked list", "Array", "B"),
            (technology, hard, "13-15", "What is a stack?", "FIFO", "LIFO", "Random access", "Sorted", "B"),
            (technology, hard, "13-15", "What is a queue?", "LIFO", "FIFO", "Random access", "Sorted", "B"),
            (technology, hard, "13-15", "What is dynamic programming?", "Runtime", "Breaking into subproblems", "Static", "Simple", "B"),
            (technology, hard, "13-15", "What is a graph in computing?", "Chart", "Nodes and edges", "Table", "List", "B"),
            (technology, hard, "13-15", "What is time complexity?", "Clock time", "Algorithm running time analysis", "Space", "Memory", "B"),
            (technology, hard, "13-15", "What is space complexity?", "Physical space", "Time", "Memory usage analysis", "Speed", "C"),
            (technology, hard, "13-15", "What is a design pattern?", "Art pattern", "Reusable solution template", "Random code", "Bug", "B"),
            
            # =====================================================================
            # ENGINEERING - Easy - 7-9
            # =====================================================================
            (engineering, easy, "7-9", "What do engineers do?", "Design and build things", "Cook", "Teach only", "Farm", "A"),
            (engineering, easy, "7-9", "What is a bridge for?", "Swimming", "Crossing over something", "Sleeping", "Eating", "B"),
            (engineering, easy, "7-9", "What shape is very strong?", "Circle", "Square", "Triangle", "Rectangle", "C"),
            (engineering, easy, "7-9", "What do wheels help us do?", "Fly", "Swim", "Sleep", "Move things easily", "D"),
            (engineering, easy, "7-9", "What is a simple machine?", "Lever", "Computer", "Phone", "TV", "A"),
            (engineering, easy, "7-9", "What is a ramp?", "Flat surface", "Inclined plane", "Vertical", "Circle", "B"),
            (engineering, easy, "7-9", "What does a pulley do?", "Makes noise", "Cooks", "Helps lift things", "Stores water", "C"),
            (engineering, easy, "7-9", "What material is strong for building?", "Paper", "Cotton", "Leaves", "Steel", "D"),
            (engineering, easy, "7-9", "What is a gear?", "Wheel with teeth", "Smooth wheel", "Square", "Triangle", "A"),
            (engineering, easy, "7-9", "What do buildings need to stand?", "Water", "Foundation", "Leaves", "Paper", "B"),
            
            # ENGINEERING - Medium - 7-9
            (engineering, medium, "7-9", "Who builds bridges?", "Civil engineer", "Computer engineer", "Chemical engineer", "Electrical engineer", "A"),
            (engineering, medium, "7-9", "What is a dam for?", "Decoration", "Control water", "Noise", "Plants", "B"),
            (engineering, medium, "7-9", "What force must buildings resist?", "Light", "Sound", "Gravity", "Color", "C"),
            (engineering, medium, "7-9", "What protects from earthquakes?", "Paint", "Windows", "Decorations", "Flexible foundations", "D"),
            (engineering, medium, "7-9", "What is a circuit?", "Path for electricity", "Food", "Plant", "Instrument", "A"),
            (engineering, medium, "7-9", "What powers electric cars?", "Gasoline", "Batteries", "Water", "Wind", "B"),
            (engineering, medium, "7-9", "What is recycling?", "Throwing away", "Burning", "Reusing materials", "Burying", "C"),
            (engineering, medium, "7-9", "What makes airplanes fly?", "Magic", "Wheels", "Water", "Wings and engines", "D"),
            (engineering, medium, "7-9", "What is insulation for?", "Temperature control", "Decoration", "Sound only", "Light", "A"),
            (engineering, medium, "7-9", "What do robots need?", "Food", "Programming", "Water", "Sunlight only", "B"),
            
            # ENGINEERING - Hard - 7-9
            (engineering, hard, "7-9", "What is renewable energy?", "Runs out", "From infinite sources", "No energy", "Old energy", "B"),
            (engineering, hard, "7-9", "What does wind turbine do?", "Decoration", "Generate electricity", "Make wind", "Stop wind", "B"),
            (engineering, hard, "7-9", "What conducts electricity well?", "Wood", "Plastic", "Copper", "Glass", "C"),
            (engineering, hard, "7-9", "Where is solar energy from?", "Moon", "Stars", "Wind", "Sun", "D"),
            (engineering, hard, "7-9", "What is an electromagnet?", "Permanent", "Magnet made by electricity", "Natural", "Weak", "B"),
            (engineering, hard, "7-9", "Why is water cycle important?", "Decoration", "Fresh water supply", "Noise", "Nothing", "B"),
            (engineering, hard, "7-9", "What does thermostat control?", "Light", "Sound", "Temperature", "Color", "C"),
            (engineering, hard, "7-9", "What is friction?", "Smooth surface", "Speed", "Color", "Resistance between surfaces", "D"),
            (engineering, hard, "7-9", "What is aerodynamics about?", "Water flow", "Air flow around objects", "Sound", "Light", "B"),
            (engineering, hard, "7-9", "What makes a boat float?", "Weight", "Buoyancy", "Speed", "Color", "B"),
            
            # =====================================================================
            # ENGINEERING - Easy - 10-12
            # =====================================================================
            (engineering, easy, "10-12", "What is mechanical engineering?", "Machines and mechanisms", "Computers only", "Buildings only", "Chemicals only", "A"),
            (engineering, easy, "10-12", "What is electrical engineering?", "Buildings", "Electricity and electronics", "Food", "Water", "B"),
            (engineering, easy, "10-12", "What is chemical engineering?", "Computers", "Buildings", "Chemical processes", "Electricity", "C"),
            (engineering, easy, "10-12", "What is aerospace engineering?", "Buildings", "Computers", "Chemicals", "Aircraft and spacecraft", "D"),
            (engineering, easy, "10-12", "What is engineering design process?", "Random building", "Systematic problem solving", "Guessing", "Copying", "B"),
            (engineering, easy, "10-12", "What is a prototype?", "Final product", "Test model", "Drawing", "Idea only", "B"),
            (engineering, easy, "10-12", "What is CAD for?", "Cooking", "Computer-aided design", "Cleaning", "Calculating only", "B"),
            (engineering, easy, "10-12", "What is structural engineering?", "Computer design", "Building structures design", "Chemical processes", "Electrical systems", "B"),
            (engineering, easy, "10-12", "What is biomechanics?", "Machines", "Mechanics of living things", "Building design", "Computers", "B"),
            (engineering, easy, "10-12", "What is materials science?", "Study of materials properties", "Building design", "Computers", "Electrical", "A"),
            
            # ENGINEERING - Medium - 10-12
            (engineering, medium, "10-12", "What is stress in engineering?", "Mental stress", "Force per unit area", "Length", "Volume", "B"),
            (engineering, medium, "10-12", "What is strain?", "Pain", "Deformation from stress", "Color change", "Temperature change", "B"),
            (engineering, medium, "10-12", "What is torque?", "Speed", "Rotational force", "Linear force", "Weight", "B"),
            (engineering, medium, "10-12", "What is horsepower?", "Horse speed", "Unit of power", "Unit of length", "Unit of mass", "B"),
            (engineering, medium, "10-12", "What is efficiency?", "Output/Input ratio", "Speed", "Size", "Weight", "A"),
            (engineering, medium, "10-12", "What is a load?", "Weight or force applied", "Speed", "Color", "Temperature", "A"),
            (engineering, medium, "10-12", "What is tensile strength?", "Compression resistance", "Pulling resistance", "Bending resistance", "Twisting resistance", "B"),
            (engineering, medium, "10-12", "What is thermal expansion?", "Size increase with temperature", "Size decrease", "No change", "Color change", "A"),
            (engineering, medium, "10-12", "What is a cantilever?", "Supported beam", "Beam fixed at one end", "Free beam", "Circular beam", "B"),
            (engineering, medium, "10-12", "What is a truss?", "Solid beam", "Framework of triangles", "Single bar", "Curved beam", "B"),
            
            # ENGINEERING - Hard - 10-12
            (engineering, hard, "10-12", "What is Young's modulus?", "Age measurement", "Stiffness measure", "Strength measure", "Speed measure", "B"),
            (engineering, hard, "10-12", "What is Poisson's ratio?", "Fish ratio", "Lateral to axial strain ratio", "Weight ratio", "Speed ratio", "B"),
            (engineering, hard, "10-12", "What is fatigue in materials?", "Tiredness", "Weakening from repeated stress", "Strengthening", "No change", "B"),
            (engineering, hard, "10-12", "What is factor of safety?", "Design strength/Expected load", "Speed/Time", "Length/Width", "Mass/Volume", "A"),
            (engineering, hard, "10-12", "What is a moment?", "Time period", "Rotational effect of force", "Linear force", "Speed", "B"),
            (engineering, hard, "10-12", "What is shear stress?", "Pulling stress", "Parallel force stress", "Compression", "Thermal", "B"),
            (engineering, hard, "10-12", "What is buckling?", "Bending", "Sudden failure under compression", "Stretching", "Twisting", "B"),
            (engineering, hard, "10-12", "What is creep in materials?", "Movement", "Deformation over time under stress", "Fast failure", "No deformation", "B"),
            (engineering, hard, "10-12", "What is hardness?", "Softness", "Resistance to indentation", "Flexibility", "Brittleness", "B"),
            (engineering, hard, "10-12", "What is ductility?", "Brittleness", "Ability to deform without breaking", "Hardness", "Stiffness", "B"),
            
            # =====================================================================
            # ENGINEERING - Easy - 13-15
            # =====================================================================
            (engineering, easy, "13-15", "What is Newton's second law?", "F = ma", "E = mc²", "V = IR", "P = IV", "A"),
            (engineering, easy, "13-15", "What is Ohm's law?", "F = ma", "V = IR", "E = mc²", "P = IV", "B"),
            (engineering, easy, "13-15", "What is power in physics?", "Energy", "Work/Time", "Force", "Speed", "B"),
            (engineering, easy, "13-15", "What is kinetic energy?", "Stored energy", "Energy of motion", "Heat energy", "Light energy", "B"),
            (engineering, easy, "13-15", "What is potential energy?", "Kinetic", "Stored energy due to position", "Heat", "Sound", "B"),
            (engineering, easy, "13-15", "What is work in physics?", "Job", "Force × Distance", "Speed", "Acceleration", "B"),
            (engineering, easy, "13-15", "What is momentum?", "Mass × Velocity", "Force", "Energy", "Power", "A"),
            (engineering, easy, "13-15", "What is impulse?", "Force × Time", "Mass × Velocity", "Energy", "Power", "A"),
            (engineering, easy, "13-15", "What is pressure?", "Force/Area", "Force × Area", "Mass/Volume", "Energy/Time", "A"),
            (engineering, easy, "13-15", "What is density?", "Mass/Volume", "Force/Area", "Energy/Time", "Power/Area", "A"),
            
            # ENGINEERING - Medium - 13-15
            (engineering, medium, "13-15", "What is Bernoulli's principle?", "Fast fluid = low pressure", "Fast fluid = high pressure", "No relation", "For solids", "A"),
            (engineering, medium, "13-15", "What is Reynolds number?", "Fluid flow type indicator", "Temperature", "Pressure", "Density", "A"),
            (engineering, medium, "13-15", "What is laminar flow?", "Turbulent", "Smooth, ordered flow", "Random", "No flow", "B"),
            (engineering, medium, "13-15", "What is turbulent flow?", "Smooth", "Chaotic, irregular flow", "No flow", "Laminar", "B"),
            (engineering, medium, "13-15", "What is viscosity?", "Fluid resistance to flow", "Density", "Pressure", "Temperature", "A"),
            (engineering, medium, "13-15", "What is continuity equation?", "A₁V₁ = A₂V₂", "F = ma", "V = IR", "P = IV", "A"),
            (engineering, medium, "13-15", "What is Pascal's law?", "Pressure transmitted equally in fluids", "F = ma", "V = IR", "Ohm's law", "A"),
            (engineering, medium, "13-15", "What is Archimedes' principle?", "Buoyancy equals displaced fluid weight", "F = ma", "V = IR", "P = IV", "A"),
            (engineering, medium, "13-15", "What is a heat engine?", "Heater", "Converts heat to work", "Work to heat", "Cooling device", "B"),
            (engineering, medium, "13-15", "What is Carnot efficiency?", "Maximum heat engine efficiency", "Minimum", "Average", "No efficiency", "A"),
            
            # ENGINEERING - Hard - 13-15
            (engineering, hard, "13-15", "What is entropy in thermodynamics?", "Energy", "Disorder measure", "Temperature", "Pressure", "B"),
            (engineering, hard, "13-15", "What is enthalpy?", "Heat content at constant pressure", "Volume", "Temperature", "Density", "A"),
            (engineering, hard, "13-15", "What is second law of thermodynamics?", "Energy conserved", "Entropy increases in isolated systems", "Mass conserved", "Momentum conserved", "B"),
            (engineering, hard, "13-15", "What is Rankine cycle?", "Refrigeration", "Steam power cycle", "Gas cycle", "No cycle", "B"),
            (engineering, hard, "13-15", "What is Otto cycle?", "Steam", "Gasoline engine cycle", "Diesel", "Refrigeration", "B"),
            (engineering, hard, "13-15", "What is Diesel cycle?", "Gasoline", "Compression ignition cycle", "Steam", "Refrigeration", "B"),
            (engineering, hard, "13-15", "What is refrigeration cycle?", "Heating", "Heat removal cycle", "Power", "No cycle", "B"),
            (engineering, hard, "13-15", "What is COP in refrigeration?", "Coefficient of Performance", "Cycle of Power", "Cost", "Center", "A"),
            (engineering, hard, "13-15", "What is heat exchanger?", "Heater only", "Transfer heat between fluids", "Cooler only", "Pump", "B"),
            (engineering, hard, "13-15", "What is conduction?", "Heat through fluid motion", "Heat through direct contact", "Radiation", "No heat transfer", "B"),
        ]

        created_count = 0
        skipped_count = 0

        for q_data in questions_data:
            topic, difficulty, age_group, question_text, opt_a, opt_b, opt_c, opt_d, correct = q_data

            # Check for duplicate
            if Question.objects.filter(question_text=question_text).exists():
                skipped_count += 1
                continue

            try:
                question = Question.objects.create(
                    question_text=question_text,
                    topic=topic,
                    difficulty=difficulty,
                    age_group=age_group,
                    base_points=4,
                    is_active=True
                )

                Option.objects.create(question=question, option_label='A', option_text=opt_a, is_correct=(correct == 'A'))
                Option.objects.create(question=question, option_label='B', option_text=opt_b, is_correct=(correct == 'B'))
                Option.objects.create(question=question, option_label='C', option_text=opt_c, is_correct=(correct == 'C'))
                Option.objects.create(question=question, option_label='D', option_text=opt_d, is_correct=(correct == 'D'))

                created_count += 1

            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error: {e}'))
                skipped_count += 1

        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully created {created_count} questions!'))
        self.stdout.write(f'⏭️  Skipped {skipped_count} duplicates')

        # Print summary
        self.stdout.write('\n--- Questions by Topic ---')
        for t in [science, mathematics, technology, engineering]:
            count = Question.objects.filter(topic=t).count()
            self.stdout.write(f'{t.name}: {count} questions')

        self.stdout.write('\n--- Questions by Age Group ---')
        for age in ['7-9', '10-12', '13-15']:
            count = Question.objects.filter(age_group=age).count()
            self.stdout.write(f'{age}: {count} questions')
