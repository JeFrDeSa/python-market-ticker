"""
Provides predefined configurations and test fixtures.

Fixtures can be reused by their scope definition
* Possible values for scope are: function, class, module, package or session.
    - function:
        The fixture is invoked once per test function.
        This is the default scope.

    - class:
        The fixture is invoked once per test class.
        It is shared across all methods in the class.

    - module:
        The fixture is invoked once per module (i.e., once per file of tests).
        It is shared across all test functions and classes in the module.

    - package:
        The fixture is invoked once per package.
        It is shared across all modules within the package.

    - session:
        The fixture is invoked once per test session.
        It is shared across all tests in all modules and packages.

    - autouse=True:
        auto use fixtures are a convenient way to make all tests
        automatically request them

Example implementation approach for a flexible test environment.

DefaultFixtureAttributes:
All attributes that might be useful during testing, available in a
dataclass as predefined fields with kw_only=True and a default value.

e.g.

    @dataclass
    class DefaultFixtureAttributes:
        user_id: int = field(kw_only=True, default=1)
        username: str = field(kw_only=True, default="Guest1")
        user_email: str = field(kw_only=True, default="Guest1@mail.com")

PredefinedTypes:
Predefined types that support the selection by the fixture, available in a
dataclass as predefined fields with kw_only=True and a default value of None.

e.g.

    @dataclass
    class AllFixtureEntities:
        user_identification: UserIdentificationEntity = field(
            init=True,
            default=None,
        )

Fixtures:
The dataclass implementation with access to the DefaultFixtureAttributes. The
__init__() method executes the fixture setup methods that are relevant.

e.g.

    @dataclass
    class Fixtures:
        attributes: DefaultFixtureAttributes = field(kw_only=True)
        entities: AllFixtureEntities = field(kw_only=True)

        def init_entities(self, attributes):
            self.entities.user_identification = \
                UserIdentificationEntity(
                    user_id=attributes.user_id,
                    username=attributes.username,
                    user_email=attributes.user_email,
                )


Set up the fixture:
The actual method that creates a new Fixtures object with optional adjusted
DefaultFixtureAttributes. The Fixtures object calls its different init method
to initialize the PredefinedTypes.

e.g.

    @pytest.fixture(scope='function')
    def fixtures00(request) -> None:
        fixtures = Fixtures(
            attributes=DefaultFixtureAttributes(user_id=2),
            entities=AllFixtureEntities(),
        )

        fixtures.init_entities(fixtures.attributes)

        request.cls.fixtures00 = fixtures


Workflow:
1. Define the required DefaultFixtureAttributes
2. Define the required PredefinedTypes
3. Initialize all predefined types within the Fixtures
4. Add a new fixture that provides an initialized Fixtures attribute
"""
# --- Standard libraries ---
# (Pythons built-in modules)

# --- Related third party imports ---
# (Modules that are installed and do not belong to the current application)

# --- Related custom package imports ---
# (Modules created for this application and installed from local packages)

# --- Local Application Imports ---
# (Modules that belong to the current application)


# “hooks” within the Pytest execution cycle allow to insert code to add or
# alter functionality. See https://pytest-with-eric.com/hooks/pytest-configure/
def pytest_configure() -> None:
    pass
